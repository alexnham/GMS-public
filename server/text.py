from twilio.rest import Client
import time

def createMessage(client, body, receiver):
    try:
        client.messages.create(
        from_='+number',
        body=body,
        to=receiver
        )
    except TwilioRestException as e:
        return e
    return 1


