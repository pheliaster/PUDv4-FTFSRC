import time
import asyncio
import aiohttp
import json
import datetime

start = time.perf_counter()

BATCH_SIZE = 20    # how many URLs to fetch concurrently per round
RETRY_DELAY = 1    # fixed seconds to wait between retries
PRINT_CHANGELOG_TO_TERMINAL = True #print changelog to terminal
ADD_EMPTY_CHANGES_TO_CHANGELOG = False

async def fetch_one(session: aiohttp.ClientSession, url: str):
    """Fetch a single url, retrying forever until it succeeds. Returns data only."""
    while True:
        try:
            async with session.get(url) as response:
                response.raise_for_status()
                json_data = await response.json()
                return json_data.get("data")
        except (aiohttp.ClientError, asyncio.TimeoutError) as e:
            print(f"{url} failed || reason : {e} || at {time.perf_counter() - start} || retrying ...")
            await asyncio.sleep(RETRY_DELAY)


async def fetch_batch(session: aiohttp.ClientSession, urls):
    """Fetch a batch of urls concurrently."""
    tasks = [fetch_one(session, i) for i in urls]
    return await asyncio.gather(*tasks)


def is_empty(data) -> bool:
    """Empty-but-200 case"""
    if data is None:
        return True
    if isinstance(data, (list, dict, str)) and len(data) == 0:
        return True
    return False


async def collect_all_data(mode: str = "known", base_url: str | None = None, url_list: list[str] | None = None,):
    """
    Single entry point with a mode switch:
      - "known": fetch a bunch of link in big patch, must be already known to have data
      - "expanding": fetch the unknown, expanding list of ids until it hits the empty data zone
    """
    results = []

    async with aiohttp.ClientSession() as session:

        if mode == "known":
            results = await fetch_batch(session, url_list)

        if mode == "expanding":
            current_offset = 0
            stop = False
            while not stop:
                batch_urls = [base_url.format(current_offset + i * 20) for i in range(BATCH_SIZE)]
                batch_results = await fetch_batch(session, batch_urls)

                for data in batch_results:
                    if is_empty(data):
                        stop = True
                        break
                    results.append(data)

                current_offset += BATCH_SIZE * 20

    return results

#credits to Claude cus I ain't understanding how this works (beside where to fix it ofc), honestly this usage of AI isn't that bad since I'm learning something?

def main():
    with open("x-database.json", 'r', encoding='utf-8') as file:
        database = json.load(file)

    BASE_URL = "https://www.speedrun.com/api/v1/runs?game=46wpg3dr&offset={}"
    all_datas = asyncio.run(collect_all_data(mode="expanding", base_url=BASE_URL))
    print("finished collecting runs' ||", time.perf_counter() - start)

    all_current_runs = []
    all_reg_player_uri = {"https://www.speedrun.com/api/v1/users/j4pe1ywj"}
    changelog = f"{datetime.datetime.now().replace(microsecond=0)} :\n"
    change_count = 0

    for run_list in all_datas:
        for run in run_list:
            all_current_runs.append(run)

            if run["id"] not in database["ids"]: #get changelog for convenient + change database if necessary
                database["runs"].append(run)
                database["ids"].append(run["id"])
                changelog += f"- Run {run["id"]} added to database\n"
                change_count += 1
            else:
                d_run = database["runs"][database["ids"].index(run["id"])]
                c_run = run
                c_id = run["id"]
                if d_run != c_run: 
                    skip_default_log = False
                    if d_run["date-time"] != c_run["date-time"]:
                        changelog += f"- Run {c_id} date of run changed\n"
                        change_count += 1
                        skip_default_log = True                        
                    if d_run["videos"] != c_run["videos"]:
                        changelog += f"- Run {c_id} footage changed\n"
                        change_count += 1
                        skip_default_log = True
                    if d_run["comment"] != c_run["comment"]:
                        changelog += f"- Run {c_id} comment changed\n"
                        change_count += 1
                        skip_default_log = True
                    if d_run["players"] != c_run["players"]:
                        changelog += f"- Run {c_id} players changed\n"
                        change_count += 1
                        skip_default_log = True
                    if d_run["times"]["primary_t"] != c_run["times"]["primary_t"]:
                        changelog += f"- Run {c_id} time changed\n"
                        change_count += 1
                        skip_default_log = True
                    if d_run["system"]["platform"] != c_run["system"]["platform"]:
                        changelog += f"- Run {c_id} platform changed\n"
                        change_count += 1
                        skip_default_log = True
                    if d_run["status"]["status"] != c_run["status"]["status"]:
                        if d_run["status"]["status"] == "new" and c_run["status"]["status"] == "verified":
                            changelog += f"- Run {c_id} verified\n"
                            change_count += 1
                        elif d_run["status"]["status"] == "new" and c_run["status"]["status"] == "rejected":
                            changelog += f"- Run {c_id} rejected\n"
                            change_count += 1
                        elif d_run["status"]["status"] == "verified" and c_run["status"]["status"] == "rejected":
                            changelog += f"- Run {c_id} changed to rejected\n"
                            change_count += 1
                        else :
                            changelog += f"- Run {c_id} changed to verified\n"
                            change_count += 1
                        skip_default_log = True
                    if d_run["category"] != c_run["category"]:
                        if c_run["category"] == "7kjp5pxk" or c_run["category"] == "q25q0782":
                            changelog += f"- Run {c_id} deprecated\n"
                            change_count += 1
                        else:
                            changelog += f"- Run {c_id} category changed\n"
                            change_count += 1
                        skip_default_log = True
                    if skip_default_log == False:
                        changelog += f"- Run {c_id} changed\n"
                        change_count += 1
                    database["runs"][database["ids"].index(run["id"])] = run

            for pl in run["players"]:
                if pl["rel"] != "guest":
                    all_reg_player_uri.add(pl["uri"])

    for d_run in database["runs"]: #check for deleted runs if there is
        if d_run not in all_current_runs:
            if d_run["links"][0]["uri"] != "deleted":
                d_run["links"][0]["uri"] = "deleted"
                changelog += f"- Run {d_run["id"]} deleted\n"
                change_count += 1

    if change_count > 0: #print changelog to file + terminal if needed
        if PRINT_CHANGELOG_TO_TERMINAL:            
            print(changelog)
            print(f"total changes : {change_count}")
        changelog += f"({change_count} changes)\n"
        with open("changelog.txt", "a", encoding="utf-8") as file:
            file.write(changelog)
    else:
        if PRINT_CHANGELOG_TO_TERMINAL:          
            print("no changes to the database")
        changelog += f"({change_count} changes)\n"
        if ADD_EMPTY_CHANGES_TO_CHANGELOG:
            with open("changelog.txt", "a", encoding="utf-8") as file:
                file.write(changelog)

    print("finished collecting runs' data ||", time.perf_counter() - start)     

    all_reg_player_data = asyncio.run(collect_all_data(mode="known", url_list= list(all_reg_player_uri)))
    database["players"] = all_reg_player_data
    print("finished collecting players' data ||", time.perf_counter() - start)

    with open("x-database.json", "w") as file:
        json.dump(database, file)
    print("finished exporting data ||", time.perf_counter() - start)

#main()