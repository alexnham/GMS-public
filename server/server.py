import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from text import createMessage
from twilio.rest import Client
from getBalance import getBalance
from flask_apscheduler import APScheduler
from flask_cors import CORS
from pytz import timezone
from solana.rpc.async_api import AsyncClient
from solders.pubkey import Pubkey
from anchorpy import *
import asyncio
import json
from functools import partial

# Load environment variables from server/.env (if present)
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

# Configuration from environment (with sensible defaults)
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID', 'account_sid')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN', 'auth_token')
TWILIO_FROM_NUMBER = os.getenv('TWILIO_FROM_NUMBER', '+number')
SOLANA_RPC_URL = os.getenv('SOLANA_RPC_URL', 'https://devnet.helius-rpc.com/?api-key=b1a4e468-34b0-4349-ac51-fb00e1ba90d8')
GMS_PROGRAM_PUBKEY = os.getenv('GMS_PROGRAM_PUBKEY', 'GQ51gAkEPwVouAfPXJeVcwuVwRpd5yFrrsUKWLh5UPs')
PORT = int(os.getenv('PORT', 5010))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

app = Flask(__name__)
CORS(app)

# Initialize APScheduler
scheduler = APScheduler()
scheduler.init_app(app)
scheduler.start()

tz = timezone('America/New_York')
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


async def get_all_accounts(program: Program, public_key: Pubkey):
    # Fetch all accounts of type `userProfile`
    profile_accounts = program.account
    accounts = await profile_accounts["UserProfile"].all()
    return accounts if accounts else []


def createJob(wallet, number):
    # Creating message based off wallet
    print(f"Creating message... \ Wallet:{wallet}, \nNumber: {number}")
    print(createMessage(client=client, body=getBalance(wallet), receiver=number))


async def reassignTasks():
    try:
        print("Starting task reassignment...")
        anchor_wallet = Wallet.local()
        gms_idl = Idl.from_json(json.dumps(json.load(open('./gms.json'))))
        gms_program_pubkey = Pubkey.from_string(GMS_PROGRAM_PUBKEY)
        connection = AsyncClient(SOLANA_RPC_URL)
        provider = Provider(connection, anchor_wallet)
        program = Program(gms_idl, gms_program_pubkey, provider)
        accounts = await get_all_accounts(program, gms_program_pubkey)
        print(f"Found {len(accounts)} accounts")

        for account in accounts:
            wallet = str(account.account.authority)
            phone = str(account.account.phone)
            time_str = str(account.account.time)
            hours, minutes = time_str.split(":")
            
            scheduler.add_job(
                id=wallet,
                func=partial(createJob, wallet, phone),
                trigger='cron',
                day_of_week="mon-sun",
                hour=int(hours),
                minute=int(minutes),
                timezone=tz
            )
        print("Task reassignment completed.")
    except Exception as e:
        print(f"Error during task reassignment: {e}")


@app.route("/getUser/<wallet>/<number>/<time>", methods=['GET'])
def get_user(wallet, number, time):
    user_data = {
        "user_id": wallet,
        "number": number,
        "time": time
    }
    extra = request.args.get("extra")
    if extra:
        user_data['extra'] = extra
    
    hours, minutes = time.split(":")
    
    try:
        print("start job creation...")
        # Use functools.partial to pass arguments to the job function
        scheduler.add_job(
            id=wallet,
            func=partial(createJob, wallet, number),
            trigger='cron',
            day_of_week="mon-sun",
            hour=int(hours),
            minute=int(minutes),
            timezone=tz
        )
        print("job created...")
    except:
        print("job reset")
        scheduler.remove_job(wallet)
        scheduler.add_job(
            id=wallet,
            func=partial(createJob, wallet, number),
            trigger='cron',
            day_of_week="mon-sun",
            hour=int(hours),
            minute=int(minutes),
            timezone=tz
        )
    
    return jsonify(user_data), 200


@app.route("/deleteUser/<wallet>", methods=['DELETE'])
def delete_user(wallet):
    try:
        scheduler.remove_job(wallet)
        print("Job deleted")
        return jsonify({"message": "Job deleted successfully"}), 200
    except Exception as e:
        print(f"Error deleting job: {e}")
        return jsonify({"message": "Error deleting job"}), 401

asyncio.run(reassignTasks())
if __name__ == "__main__":
    app.run(debug=FLASK_DEBUG, port=PORT)

