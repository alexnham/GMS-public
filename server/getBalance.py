import requests
import json

def get_assets_by_owner(pageCount,ownerAddress):
    url = "https://mainnet.helius-rpc.com/?api-key=b1a4e468-34b0-4349-ac51-fb00e1ba90d8"
    payload = {
        "jsonrpc": "2.0",
        "id": "my-id",
        "method": "getAssetsByOwner",
        "params": {
            "ownerAddress": ownerAddress,
            "page": pageCount,
            "limit": 1000,
            "displayOptions": {
                "showFungible": True,
                "showCollectionMetadata": False
            }
        }
    }
    headers = {
        "Content-Type": "application/json"
    }

    response = requests.post(url, headers=headers, data=json.dumps(payload))
    result = response.json()
    if 'error' not in result:
        return result['result']
    return None
def getBalance(ownerAddress):
    body = ""
    balance = 0
    total = 0
    pageCount = 1
    totalPageDollar = 0
    while(totalPageDollar != -1):
        totalPageDollar = 0
        result = get_assets_by_owner(pageCount=pageCount,ownerAddress=ownerAddress)
        if result == None:
            break
        for i in result['items']:
            if 'token_info' in i:
                if 'price_info' in i['token_info']:
                    balance = i['token_info']['balance']
                    for j in range(i['token_info']['decimals']):
                        balance /= 10
                    body += f"Your {balance} {i['token_info']['symbol']} is worth ${i['token_info']['price_info']['total_price']:,.2f}\n"
                    totalPageDollar += i['token_info']['price_info']['total_price']
        if(totalPageDollar == 0):
            totalPageDollar = -1
        else:
            total += totalPageDollar
            pageCount+=1
    body += f"Your total is ${total:,.2f}"
    return body
