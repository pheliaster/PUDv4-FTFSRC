import asyncio
import aiohttp
import json
import time

start = time.perf_counter()

async def fetch_one(session: aiohttp.ClientSession, url: str):
    while True:
        try:
            async with session.get(url) as response:
                response.raise_for_status()
                json_data = await response.json()
                return json_data.get("data")
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(f"failed | reason : {e} | at {time.perf_counter() - start} | retrying ...")
            await asyncio.sleep(1)


async def fetch_batch(session: aiohttp.ClientSession, ids):
    tasks = [fetch_one(session, i) for i in ids]
    return await asyncio.gather(*tasks)

async def collect_all_data(urls: list[str] | None = None):
    async with aiohttp.ClientSession() as session:
        results = await fetch_batch(session, urls)
        return results

def check_count(value, gamemode): # 0 = survivor / 1 = beast
    if gamemode == 0:
        if "1" in value or "One" in value:
            return 1, "One Player"
        elif "2" in value or "Two" in value:
            return 2, "Two Players"
        elif "3" in value or "Three" in value:
            return 3, "Three Players"
        elif "4" in value or "Four" in value:
            return 4, "Four Players"
        else:
            return -1, "Unknown Player Count"
    else:
        if "1" in value or "One" in value:
            return 1, "One Capture"
        elif "2" in value or "Two" in value:
            return 2, "Two Captures"
        elif "3" in value or "Three" in value:
            return 3, "Three Captures"
        elif "4" in value or "Four" in value:
            return 4, "Four Captures"
        else:
            return -1, "Unknown Capture Count"    
    
def check_name(value: str):
    if "Facility_0" in value:
        return "Facility_0"
    elif "Homestead" in value:
        return "Homestead"
    elif "Airport" in value:
        return "Airport"
    elif "Abandoned Prison" in value:
        return "Abandoned Prison"
    elif "Library" in value:
        return "Library"
    elif "Abandoned Facility" in value:
        return "Abandoned Facility Optimus"
    elif "Forgotten Facility" in value:
        return "Forgotten Facility"
    elif "Nuclear Power Plant" in value:
        return "Nuclear Power Plant"
    elif "Haunted Mansion" in value:
        return "Haunted Mansion"
    elif "Backrooms" in value:
        return "Backrooms"
    elif "Toy Workshop" in value:
        return "Toy Workshop"
    elif "School" in value:
        return "School"
    elif "Sewer Treatment Plant" in value:
        return "Sewer Treatment Plant"
    elif "Laboratory Complex" in value:
        return "Laboratory Complex"
    elif "Arcade" in value:
        return "Arcade"
    elif "Arctic Station" in value:
        return "Arctic Station"
    elif "Sanctuary Zoo" in value:
        return "Sanctuary Zoo"
    elif "Spaceship" in value:
        return "Spaceship"
    elif "Ghost Town" in value:
        return "Ghost Town"
    elif "Shopping Center" in value:
        return "Shopping Center"
    elif "Phantom Hotel" in value:
        return "Phantom Hotel"
    else :
        return "Unknown Map"
    
def main():
    with open("x-extras-modified.json", 'r', encoding='utf-8') as file:
        modified_extras = json.load(file)    
    all_variables_url = ["https://www.speedrun.com/api/v1/games/46wpg3dr", "https://www.speedrun.com/api/v1/categories/7dg6l4gk/variables","https://www.speedrun.com/api/v1/categories/n2yg8772/variables","https://www.speedrun.com/api/v1/categories/wk65l5e2/variables", "https://www.speedrun.com/api/v1/categories/zdn4m1qk/variables", "https://www.speedrun.com/api/v1/categories/7kjp5pxk/variables", "https://www.speedrun.com/api/v1/categories/q25q0782/variables"]
    all_variables = asyncio.run(collect_all_data(urls=list(all_variables_url)))
    category = {}

    var = all_variables[1]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            category_id = "7dg6l4gk" + k0 + k1
            category[f"{category_id}"] = { "id" : category_id }
            category[f"{category_id}"]["name"] = var[0]["values"]["values"][f"{k0}"]["label"] + " " + var[1]["values"]["values"][f"{k1}"]["label"]
            category[f"{category_id}"]["gamemode"] = 0
            category[f"{category_id}"]["map"] = check_name(var[0]["values"]["values"][f"{k0}"]["label"])
            category[f"{category_id}"]["count"] = check_count(var[1]["values"]["values"][f"{k1}"]["label"], 0)[0]
            category[f"{category_id}"]["associate"] = 0
            category[f"{category_id}"]["associate-id"] = None

    var = all_variables[2]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            category_id = "n2yg8772" + k0 + k1
            category[f"{category_id}"] = { "id" : category_id }
            category[f"{category_id}"]["name"] = var[0]["values"]["values"][f"{k0}"]["label"] + " " + var[1]["values"]["values"][f"{k1}"]["label"]
            category[f"{category_id}"]["gamemode"] = 1
            category[f"{category_id}"]["map"] = check_name(var[0]["values"]["values"][f"{k0}"]["label"])
            category[f"{category_id}"]["count"] = check_count(var[1]["values"]["values"][f"{k1}"]["label"], 1)[0]
            category[f"{category_id}"]["associate"] = 0
            category[f"{category_id}"]["associate-id"] = None

    var = all_variables[3]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            for k2 in var[2]["values"]["values"]:
                category_id = k0 + k1 + k2
                category[f"{category_id}"] = { "id" : category_id }
                if k0 == "qj70zmeq":
                    category[f"{category_id}"]["name"] = var[1]["values"]["values"][f"{k1}"]["label"] + " " + check_count(var[2]["values"]["values"][f"{k2}"]["label"], 0)[1]
                    category[f"{category_id}"]["gamemode"] = 0
                    category[f"{category_id}"]["map"] = check_name(var[1]["values"]["values"][f"{k1}"]["label"])
                    category[f"{category_id}"]["count"] = check_count(var[2]["values"]["values"][f"{k2}"]["label"], 0)[0]
                else:
                    category[f"{category_id}"]["name"] = var[1]["values"]["values"][f"{k1}"]["label"] + " " + check_count(var[2]["values"]["values"][f"{k2}"]["label"], 1)[1]
                    category[f"{category_id}"]["gamemode"] = 1
                    category[f"{category_id}"]["map"] = check_name(var[1]["values"]["values"][f"{k1}"]["label"])
                    category[f"{category_id}"]["count"] = check_count(var[2]["values"]["values"][f"{k2}"]["label"], 1)[0]                  
                category[f"{category_id}"]["associate"] = 0
                category[f"{category_id}"]["associate-id"] = None

    var = all_variables[4]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            for k2 in var[2]["values"]["values"]:
                category_id = k0 + k1 + k2
                category[f"{category_id}"] = { "id" : category_id }
                if k0 == "814gy5j1":
                    category[f"{category_id}"]["name"] = "(VIP) " + var[1]["values"]["values"][f"{k1}"]["label"] + " " + check_count(var[2]["values"]["values"][f"{k2}"]["label"], 0)[1]
                    category[f"{category_id}"]["gamemode"] = 0
                    category[f"{category_id}"]["map"] = check_name(var[1]["values"]["values"][f"{k1}"]["label"])
                    category[f"{category_id}"]["count"] = check_count(var[2]["values"]["values"][f"{k2}"]["label"], 0)[0]
                else:
                    category[f"{category_id}"]["name"] = "(VIP) " + var[1]["values"]["values"][f"{k1}"]["label"] + " " + check_count(var[2]["values"]["values"][f"{k2}"]["label"], 1)[1]
                    category[f"{category_id}"]["gamemode"] = 1
                    category[f"{category_id}"]["map"] = check_name(var[1]["values"]["values"][f"{k1}"]["label"])
                    category[f"{category_id}"]["count"] = check_count(var[2]["values"]["values"][f"{k2}"]["label"], 1)[0]                  
                category[f"{category_id}"]["associate"] = 1
                category[f"{category_id}"]["associate-id"] = None           

    var = all_variables[5]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            category_id = "7kjp5pxk" + k0 + k1
            category[f"{category_id}"] = { "id" : category_id }
            category[f"{category_id}"]["name"] = "(OLD) " + var[0]["values"]["values"][f"{k0}"]["label"] + " " + check_count(var[1]["values"]["values"][f"{k1}"]["label"], 0)[1]
            category[f"{category_id}"]["gamemode"] = 0
            category[f"{category_id}"]["map"] = check_name(var[0]["values"]["values"][f"{k0}"]["label"])
            category[f"{category_id}"]["count"] = check_count(var[1]["values"]["values"][f"{k1}"]["label"], 0)[0]
            category[f"{category_id}"]["associate"] = 2
            category[f"{category_id}"]["associate-id"] = None 

    var = all_variables[6]
    for k0 in var[0]["values"]["values"]:
        for k1 in var[1]["values"]["values"]:
            category_id = "q25q0782" + k0 + k1
            category[f"{category_id}"] = { "id" : category_id }
            category[f"{category_id}"]["name"] = "(OLD) " + var[0]["values"]["values"][f"{k0}"]["label"] + " " + check_count(var[1]["values"]["values"][f"{k1}"]["label"], 1)[1]
            category[f"{category_id}"]["gamemode"] = 1
            category[f"{category_id}"]["map"] = check_name(var[0]["values"]["values"][f"{k0}"]["label"])
            category[f"{category_id}"]["count"] = check_count(var[1]["values"]["values"][f"{k1}"]["label"], 1)[0]
            category[f"{category_id}"]["associate"] = 2
            category[f"{category_id}"]["associate-id"] = None 

    for id in category:
        if category[f"{id}"]["associate"] == 2 or category[f"{id}"]["associate"] == 3:
            for associate_id in category:
                origin_cat = category[f"{id}"]
                asso_cat = category[f"{associate_id}"]
                if asso_cat["associate"] == 0 and origin_cat["gamemode"] == asso_cat["gamemode"] and origin_cat["map"] == asso_cat["map"] and origin_cat["count"] == asso_cat["count"] :
                    category[f"{id}"]["associate-id"] = associate_id
                    break
            if category[f"{id}"]["associate"] == 3 and category[f"{id}"]["associate-id"] == None:
                category[f"{id}"]["associate"] = 0

    var = all_variables[0]
    all_platform_uri = []
    for platform in var["platforms"]:
        all_platform_uri.append(f"https://www.speedrun.com/api/v1/platforms/{platform}")
    all_platforms = asyncio.run(collect_all_data(urls=list(all_platform_uri)))
    platforms = {}
    for platform in all_platforms:
        platforms[f"{platform["id"]}"] = platform["name"]

    extras = {}
    extras["category"] = category
    extras["platforms"] = platforms
    extras = extras | modified_extras
    with open("x-extras.json", "w") as file:
        json.dump(extras, file)
        
    print("finished exporting extras ||", time.perf_counter() - start)

#main()
#Remember to run this code once in a while every time a new map is added to the roster !