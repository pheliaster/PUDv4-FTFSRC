import data_getter
import json
import time, datetime
from copy import deepcopy

start = time.perf_counter()
NOW_DATE = datetime.datetime.today()
ALLOW_PRIVATE_SERVER = False
ALLOW_DEPRECATED_ON_PB = False
PRINT_HISTORY_PROGRESS_TO_TERMINAL = False
MINIMUN_WR_REQUIREMENT = 10

def txt_to_dt(txt):
  """
      - FORMAT YYYY-MM-DD hh:mm:ss
      - POSIT  01234567890123456789
  """
  if txt:
    return datetime.datetime(int(txt[0:4]), int(txt[5:7]), int(txt[8:10]), int(txt[11:13]), int(txt[14:16]), int(txt[17:19]))
  else:
    return None

def time_check(time):
  if time < 10:
    return f"0{time}"
  else: return f"{time}"
def format_time(time):
  if time < 60:
    return f"00:{time_check(time)}"
  elif time >= 60 and time < 3600:
    return f"{time_check(time//60)}:{time_check(time - (time//60)*60)}"
  else:
    return f"{time_check(time//3600)}:{time_check(time//60 - (time//3600)*60)}:{time_check(time - ((time//3600)*3600 + (time//60 - (time//3600)*60)*60))}"
def format_time2(time):
  if time < 60:
    return f"{time}s"
  elif time >= 60 and time < 3600:
    return f"{time//60}m{time_check(time - (time//60)*60)}s"
  else:
    return f"{time//3600}h{time_check(time//60 - (time//3600)*60)}m{time_check(time - ((time//3600)*3600 + (time//60 - (time//3600)*60)*60))}s"

def rework_runs_and_players_data():
  with open("x-database.json", 'r', encoding='utf-8') as file:
    database = json.load(file)
  with open("x-extras.json", 'r', encoding='utf-8') as file:
    extras = json.load(file)

  reworked_player_queue_list = {}
  for player in database["players"]:
    reworked_player_queue_list[f"{player["id"]}"] = {
      "id" : player["id"],
      "name" : player["names"]["international"],
      "country" : player["location"]["country"]["names"]["international"] if player["location"] else None
    }
  for add_p_id in extras["additional_registered_username"]:
    reworked_player_queue_list[f"{add_p_id}"] = extras["additional_registered_username"][f"{add_p_id}"]

  position = 0
  valid_position = 0
  reworked_run_list = []
  valid_reworked_run_list = []
  date_of_interest = set()
  
  for run in database["runs"]:
    position += 1
    reworked_run = {}
    reworked_run["id"] = run["id"]
    reworked_run["position"] = position
    reworked_run["valid-position"] = -1

    reworked_run["category"] = {}
    reworked_run["status"] = {}
    reworked_run["status"]["current"] = run["status"]["status"]
    if run["status"]["status"] == "new":
      reworked_run["status"]["current"] = "pending"
    elif run["status"]["status"] == "rejected":
      reworked_run["status"]["rejected-reason"] = run["status"]["reason"]
    if run["links"][0]["uri"] == "deleted":
      reworked_run["status"]["is-deleted"] = True

    try:
      if run["category"] == "7dg6l4gk":
        category_id = "7dg6l4gk" + run["values"]["ylqmzpmn"] + run["values"]["gnxvz4jl"]
      elif run["category"] == "n2yg8772":
        category_id = "n2yg8772" + run["values"]["9l774k9l"] + run["values"]["yn259g0n"]
      elif run["category"] == "wk65l5e2":
        category_id = run["values"]["onvymwrn"] + run["values"]["ql695jxl"] + run["values"]["ylpk42v8"]
      elif run["category"] == "7kjp5pxk":
        category_id = "7kjp5pxk" + run["values"]["wlewoo4l"] + run["values"]["38dooe0l"]
        reworked_run["status"]["is-deprecated"] = True
      elif run["category"] == "q25q0782":
        category_id = "q25q0782" + run["values"]["wl31kkv8"] + run["values"]["gnx003xn"]
        reworked_run["status"]["is-deprecated"] = True
      else:
        category_id = run["values"]["78965r58"] + run["values"]["2lgr2o6n"] + run["values"]["5lyjjegl"]
        reworked_run["status"]["is-in-private-server"] = True
      reworked_run["category"] = extras["category"][f"{category_id}"]
    except:
      reworked_run["category"] = {
        "id" : None,
        "name" : "Unknown Map Unknown Count",
        "gamemode" : -1,
        "count" : -1,
        "map" : "Unknown Map",
        "category-type" : -1,
      }
      reworked_run["status"]["is-orphaned"] = True

    reworked_run["times"] = {
      "time" : run["times"]["primary_t"],
      "time-in-format" : format_time(run["times"]["primary_t"]),
      "grade" : 0
    }
    try:
      grade_id = f"{reworked_run["category"]["gamemode"]}_{reworked_run["category"]["count"]}"
      grade_list = extras["grade_time"][f"{grade_id}"]
      for index in range(0, len(grade_list), 1):
        if run["times"]["primary_t"] < grade_list[index]:
          reworked_run["times"]["grade"] = len(grade_list) - index
          break
    except:
      pass

    reworked_run["placement"] = None
    reworked_run["players"] = {
      "players" : [],
      "players-id-set" : [],
      "players-in-format" : ""
    }
    list_of_name = []
    for runner in run["players"] :
      if runner["rel"] == "user":
        if reworked_player_queue_list[f"{runner["id"]}"]["name"] in extras["additional_username_changes"]:
          p_id = extras["additional_username_changes"][f"{reworked_player_queue_list[f"{runner["id"]}"]["name"]}"]
          reworked_run["players"]["players"].append(reworked_player_queue_list[f"{p_id}"])
          reworked_run["players"]["players-id-set"].append(p_id)
          list_of_name.append(reworked_player_queue_list[f"{p_id}"]["name"])
        else:
          reworked_run["players"]["players"].append(reworked_player_queue_list[f"{runner["id"]}"])
          reworked_run["players"]["players-id-set"].append(runner["id"])
          list_of_name.append(reworked_player_queue_list[f"{runner["id"]}"]["name"])
      else:
        if runner["name"] in extras["additional_username_changes"]:
          p_id = extras["additional_username_changes"][f"{runner["name"]}"]
          reworked_run["players"]["players"].append(reworked_player_queue_list[f"{p_id}"])
          reworked_run["players"]["players-id-set"].append(p_id)
          list_of_name.append(reworked_player_queue_list[f"{p_id}"]["name"])
        else:
          reworked_run["players"]["players"].append({
            "id" : None,
            "name" : runner["name"],
            "country" : None
          })
          list_of_name.append(f"@{runner["name"]}")
    reworked_run["players"]["players-in-format"] = ", ".join(list_of_name)      

    reworked_run["date"] = {
        "submitted-date" : None,
        "verified-date" : None,
        "rejected-date" : None,
        "deprecated-date" : None
      }    
    reworked_run["date"]["submitted-date"] = run["submitted"]
    if run["status"]["status"] == "verified":
      reworked_run["date"]["verified-date"] = run["status"]["verify-date"]
    elif run["status"]["status"] == "rejected":
      reworked_run["date"]["rejected-date"] = f"{txt_to_dt(run["submitted"]) + datetime.timedelta(hours=1)}Z"
    else: pass
    if run["id"] in extras["redate_verified_date"]:
      reworked_run["date"]["verified-date"] = extras["redate_verified_date"][f"{run["id"]}"]
    if run["id"] in extras["redate_rejected_date"]:
      reworked_run["date"]["rejected-date"] = extras["redate_rejected_date"][f"{run["id"]}"]
      date_of_interest.add(f"{txt_to_dt(extras["redate_rejected_date"][f"{run["id"]}"])}")
    if "is-deprecated" in reworked_run["status"] and reworked_run["status"]["current"] == "verified":
      reworked_run["date"]["deprecated-date"] = "Unknown"
      if run["id"] in extras["redate_deprecated_date"]:
        reworked_run["date"]["deprecated-date"] = extras["redate_deprecated_date"][f"{run["id"]}"]
        date_of_interest.add(f"{txt_to_dt(extras["redate_deprecated_date"][f"{run["id"]}"])}")

    if run["status"]["status"] != "new":
      reworked_run["examiner"] = reworked_player_queue_list[f"{run["status"]["examiner"]}"]["name"]
    else:
      reworked_run["examiner"] = None
    reworked_run["platform"] = extras["platforms"][f"{run["system"]["platform"]}"]
    reworked_run["link"] = run["weblink"]
    reworked_run["comment"] = run["comment"]
    if "links" in run["videos"]:
      reworked_run["run_footage"] = run["videos"]["links"][0]["uri"]
    else:
      reworked_run["run_footage"] = run["videos"]["text"]
    reworked_run["run-in-format"] = reworked_run["category"]["name"] + " at " + reworked_run["times"]["time-in-format"]

    reworked_run_list.append(reworked_run)
    if reworked_run["status"]["current"] != "pending" and "is-orphaned" not in reworked_run["status"] and "is-deleted" not in reworked_run["status"] and reworked_run["category"]["count"] != -1 and reworked_run["category"]["map"] != "Unknown Map":
      if reworked_run["status"]["current"] == "verified" or reworked_run["date"]["verified-date"] != None:
        valid_position += 1
        reworked_run["valid-position"] = valid_position
        valid_reworked_run_list.append(reworked_run)

  reworked_player_list = []
  reworked_player_list_indexer = []
  for p_id in reworked_player_queue_list:
    reworked_player_list_indexer.append(p_id)
    reworked_player = {
      "id" : p_id,
      "name" : reworked_player_queue_list[f"{p_id}"]["name"],
      "country" : reworked_player_queue_list[f"{p_id}"]["country"],
      "runs" : [],
      "run-count" : 0,
      "total-time" : 0,
      "total-time-in-format" : "",
      "survivor" : {
        "runs" : [],
        "count" : 0,
        "personal-best" : {
          "one" : None,
          "two" : None,
          "three" : None,
          "four" : None
        },
        "placement" : {
          "first-place" : [],
          "first-place-count" : 0,
          "second-place" : [],
          "second-place-count" : 0,
          "third-place" : [],
          "third-place-count" : 0,
          "fourth-place" : [],
          "fourth-place-count" : 0,
        },
        "sub2-runs" : [],
        "sub2-run-count" : 0
      },
      "beast" : {
        "runs" : [],
        "count" : 0,
        "personal-best" : {
          "one" : None,
          "two" : None,
          "three" : None,
          "four" : None
        },
        "placement" : {
          "first-place" : [],
          "first-place-count" : 0,
          "second-place" : [],
          "second-place-count" : 0,
          "third-place" : [],
          "third-place-count" : 0,
          "fourth-place" : [],
          "fourth-place-count" : 0,
        }, 
      }
    }
    reworked_player_list.append(reworked_player)

  reworked_list = {
    "runs" : reworked_run_list,
    "valid_runs" : valid_reworked_run_list,
    "date_of_interest" : list(date_of_interest),
    "players" : reworked_player_list,
    "p_indexer" : reworked_player_list_indexer,
    "player-queue-list": reworked_player_queue_list
  }
  return reworked_list

def get_current_data(reworked, date: datetime = NOW_DATE):
  with open("x-extras.json", 'r', encoding='utf-8') as file:
    extras = json.load(file)
  reworked_runs = sorted(deepcopy(reworked["runs"]), key=lambda r: r["times"]["time"])
  reworked_players = deepcopy(reworked["players"])
  reworked_player_indexer = deepcopy(reworked["p_indexer"])

  category_holder = {}
  category_holder_for_wrl = {}
  for cat_id in extras["category"]:
    category = extras["category"][f"{cat_id}"]
    category_holder[f"{cat_id}"] = {
      "runs" : [],
      "players" : [],
      "closest-tied-index" : 0
    }
    if category["category-type"] == 0 or category["category-type"] == 1:
      if category["map"] != "Forgotten Facility" and category["map"] != "Sewer Treatment Plant" and category["map"] != "Laboratory Complex":
        category_holder_for_wrl[f"{category["map"]}"] = [0, 0, 0, 0, 0, 0, 0, 0]

  
  for run in reworked_runs:
    if txt_to_dt(run["date"]["submitted-date"]) > date:
      break

    if run["status"]["current"] == "verified" and "is-deleted" not in run["status"] and "is-orphaned" not in run["status"] :

      if set(run["players"]["players-id-set"]) not in category_holder[f"{run["category"]["id"]}"]["players"]:
        category_holder[f"{run["category"]["id"]}"]["players"].append(set(run["players"]["players-id-set"]))
        category_holder[f"{run["category"]["id"]}"]["runs"].append(run)
        category_runs = category_holder[f"{run["category"]["id"]}"]["runs"]
        if category_runs.index(run) > 0 and run["times"]["time"] ==  category_runs[category_runs.index(run) - 1]["times"]["time"]:
          run["placement"] = category_holder[f"{run["category"]["id"]}"]["closest-tied-index"]
        else:
          run["placement"] = category_runs.index(run) + 1
          category_holder[f"{run["category"]["id"]}"]["closest-tied-index"] = category_runs.index(run) + 1
      else:
        run["placement"] = "obsolete"

      allow_personal_best = True
      allow_placement = True
      if "is-in-private-server" in run["status"] and not ALLOW_PRIVATE_SERVER:
        allow_placement = False
        allow_personal_best = False
      if "is-deprecated" in run["status"]:
        allow_placement = False
        if not ALLOW_DEPRECATED_ON_PB :
          allow_personal_best = False

      for p_id in run["players"]["players-id-set"]:
        player = reworked_players[reworked_player_indexer.index(p_id)]

        player["runs"].append(run)
        player["run-count"] += 1
        player["total-time"] += run["times"]["time"]
        player["total-time-in-format"] = format_time2(player["total-time"])
        if run["category"]["gamemode"] == 0:
          player["survivor"]["runs"].append(run)
          player["survivor"]["count"] += 1

          if allow_personal_best:
            if run["category"]["count"] == 1 :
              current_cc = player["survivor"]["personal-best"]["one"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["survivor"]["personal-best"]["one"] = run
              elif not current_cc:
                player["survivor"]["personal-best"]["one"] = run
            elif run["category"]["count"] == 2:
              current_cc = player["survivor"]["personal-best"]["two"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["survivor"]["personal-best"]["two"] = run
              elif not current_cc:
                player["survivor"]["personal-best"]["two"] = run         
            elif run["category"]["count"] == 3:
              current_cc = player["survivor"]["personal-best"]["three"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["survivor"]["personal-best"]["three"] = run
              elif not current_cc:
                player["survivor"]["personal-best"]["three"] = run  
            else:
              current_cc = player["survivor"]["personal-best"]["four"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["survivor"]["personal-best"]["four"] = run
              elif not current_cc:
                player["survivor"]["personal-best"]["four"] = run   
          if allow_placement :
            if run["placement"] == 1:
              player["survivor"]["placement"]["first-place"].append(run)
              player["survivor"]["placement"]["first-place-count"] += 1
            elif run["placement"] == 2 :
              player["survivor"]["placement"]["second-place"].append(run)
              player["survivor"]["placement"]["second-place-count"] += 1
            elif run["placement"] == 3 :
              player["survivor"]["placement"]["third-place"].append(run)
              player["survivor"]["placement"]["third-place-count"] += 1
            elif run["placement"] == 4 :
              player["survivor"]["placement"]["fourth-place"].append(run)
              player["survivor"]["placement"]["fourth-place-count"] += 1

          if run["times"]["time"] < 120 and run["id"] not in extras["sub2_exception"]:
            player["survivor"]["sub2-runs"].append(run)
            player["survivor"]["sub2-run-count"] += 1
            grade_list = extras["grade_time"]["sub2"]
            for index in range(0, len(grade_list), 1):
              if run["times"]["time"] < grade_list[index]:
                run["times"]["sub2-grade"] = len(grade_list) - index
                break    

        else:
          player["beast"]["runs"].append(run)
          player["beast"]["count"] += 1

          if "is-in-private-server" not in run["status"] and "is-deprecated" not in run["status"]:
            if run["category"]["count"] == 1 :
              current_cc = player["beast"]["personal-best"]["one"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["beast"]["personal-best"]["one"] = run
              elif not current_cc:
                player["beast"]["personal-best"]["one"] = run
            elif run["category"]["count"] == 2:
              current_cc = player["beast"]["personal-best"]["two"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["beast"]["personal-best"]["two"] = run
              elif not current_cc:
                player["beast"]["personal-best"]["two"] = run         
            elif run["category"]["count"] == 3:
              current_cc = player["beast"]["personal-best"]["three"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["beast"]["personal-best"]["three"] = run
              elif not current_cc:
                player["beast"]["personal-best"]["three"] = run  
            else:
              current_cc = player["beast"]["personal-best"]["four"]
              if current_cc and current_cc["times"]["time"] > run["times"]["time"]:
                player["beast"]["personal-best"]["four"] = run
              elif not current_cc:
                player["beast"]["personal-best"]["four"] = run
          if allow_placement :
            if run["placement"] == 1:
              player["beast"]["placement"]["first-place"].append(run)
              player["beast"]["placement"]["first-place-count"] += 1
            elif run["placement"] == 2 :
              player["beast"]["placement"]["second-place"].append(run)
              player["beast"]["placement"]["second-place-count"] += 1
            elif run["placement"] == 3 :
              player["beast"]["placement"]["third-place"].append(run)
              player["beast"]["placement"]["third-place-count"] += 1
            elif run["placement"] == 4 :
              player["beast"]["placement"]["fourth-place"].append(run)
              player["beast"]["placement"]["fourth-place-count"] += 1

      if run["category"]["category-type"] == 0 or run["category"]["category-type"] == 1:
        if run["placement"] == 1:
          try:
            category_holder_for_wrl[f"{run["category"]["map"]}"][(4*(run["category"]["gamemode"]) + run["category"]["count"]) - 1] = run["times"]["time"]
          except: pass

        reworked_players[reworked_player_indexer.index(p_id)] = player

  return reworked_runs, reworked_players, category_holder_for_wrl

def get_world_record_count_overtime(reworked):
  with open("x-extras.json", 'r', encoding='utf-8') as file:
    extras = json.load(file)
  valid_reworked_runs = sorted(deepcopy(reworked["valid_runs"]), key=lambda r: txt_to_dt(r["date"]["verified-date"]))
  date_of_interest = sorted(reworked["date_of_interest"], key=lambda d: txt_to_dt(d))
  player_list_simplify = deepcopy(reworked["player-queue-list"])
   
  category_holder = {}
  history_holder = {}
  current_history = {}
  previous_history = {}
  list_of_approved = set()
  history_changelog = f"{len(date_of_interest)}\n"

  for cat_id in extras["category"]:
    category_holder[f"{cat_id}"] = {
      "name" : extras["category"][f"{cat_id}"]["name"],
      "runs" : [],
      "previous-wr-holder" : []
    }

  dep_date_index = 0
  run_index = 0
  active_run_list = []
  while True:
    if run_index < len(valid_reworked_runs):
      current_run = valid_reworked_runs[run_index]
    else:
      break

    if dep_date_index < len(date_of_interest):
      current_deprecated_date = txt_to_dt(date_of_interest[dep_date_index])
    else:
      current_deprecated_date = NOW_DATE.replace(microsecond=0)

    if "is-in-private-server" in current_run["status"] or current_run["date"]["deprecated-date"] == "Unknown":
      run_index += 1
      continue

    current_date = txt_to_dt(current_run["date"]["verified-date"])
    if current_date < current_deprecated_date:
      active_run_list.append(current_run)
      category_id = current_run["category"]["id"]
      category_holder[f"{category_id}"]["runs"].append(current_run)
      history_changelog += f"{current_date}: \n"
      loser = []
      gainer = []

      category_runs = sorted(category_holder[f"{category_id}"]["runs"], key=lambda r: r["times"]["time"])
      new_wr_holder = []
      for run in category_runs:
        if category_runs.index(run) == 0:
          for id in run["players"]["players-id-set"]:
            new_wr_holder.append(id)
        else:
          previous_run = category_runs[category_runs.index(run) - 1]
          if run["times"]["time"] != previous_run["times"]["time"]:
            break
          else:
            for id in run["players"]["players-id-set"]:
              new_wr_holder.append(id)
      old_wr_holder = category_holder[f"{category_id}"]["previous-wr-holder"]
      if new_wr_holder != old_wr_holder:
        for id in new_wr_holder:
          if id not in current_history:
            current_history[f"{id}"] = {}
            current_history[f"{id}"]["name"] = player_list_simplify[f"{id}"]["name"]
            current_history[f"{id}"]["count"] = 1
            current_history[f"{id}"]["high"] = 1
            history_changelog += f" - {current_history[f"{id}"]["name"]}:{current_history[f"{id}"]["count"]} (+1)\n"
            gainer.append(player_list_simplify[f"{id}"]["name"])
          else:
            current_history[f"{id}"]["count"] += 1
            if current_history[f"{id}"]["high"] < current_history[f"{id}"]["count"]:
              current_history[f"{id}"]["high"] = current_history[f"{id}"]["count"]
            if current_history[f"{id}"]["high"] >= MINIMUN_WR_REQUIREMENT:
              list_of_approved.add(id)
            history_changelog += f" - {current_history[f"{id}"]["name"]}:{current_history[f"{id}"]["count"]} (+1)\n"
            gainer.append(player_list_simplify[f"{id}"]["name"])
        for id in old_wr_holder:
          current_history[f"{id}"]["count"] -= 1
          history_changelog += f" - {current_history[f"{id}"]["name"]}:{current_history[f"{id}"]["count"]} (-1)\n"
          loser.append(player_list_simplify[f"{id}"]["name"])

        if len(gainer) > 0:
          history_changelog += f"({", ".join(gainer)} gains {run["run-in-format"]} | {run["link"]})\n"
        if len(loser) > 0:
          history_changelog += f"({", ".join(loser)} loses {run["run-in-format"]}  | {run["link"]})\n"
      
      category_holder[f"{category_id}"]["runs"] = category_runs
      category_holder[f"{category_id}"]["previous-wr-holder"] = new_wr_holder
      run_index += 1

    else:
      filler_runs = []
      current_date = current_deprecated_date
      deprecated_process = {}

      for active_run in active_run_list:
        update_category = False
        if active_run["date"]["deprecated-date"] and not active_run["date"]["rejected-date"]:
          if txt_to_dt(active_run["date"]["deprecated-date"]) <= current_deprecated_date:
            update_category = True
          else:
            filler_runs.append(active_run) 
        elif not active_run["date"]["deprecated-date"] and active_run["date"]["rejected-date"]:
          if txt_to_dt(active_run["date"]["rejected-date"]) <= current_deprecated_date:
            update_category = True
          else:
            filler_runs.append(active_run) 
        elif active_run["date"]["deprecated-date"] and active_run["date"]["rejected-date"]:
          if txt_to_dt(active_run["date"]["deprecated-date"]) <= current_deprecated_date:
            update_category = True
          else:
            filler_runs.append(active_run) 
        else:
          filler_runs.append(active_run)

        if update_category:
          category_id = active_run["category"]["id"]
          category_holder[f"{category_id}"]["runs"].remove(active_run)              
          #Checking for wr holder
          category_runs = sorted(category_holder[f"{category_id}"]["runs"], key=lambda r: r["times"]["time"])
          new_wr_holder = []
          for run in category_runs:
            if category_runs.index(run) == 0:
              for id in run["players"]["players-id-set"]:
                new_wr_holder.append(id)
            else:
              previous_run = category_runs[category_runs.index(run) - 1]
              if run["times"]["time"] != previous_run["times"]["time"]:
                break
              else:
                for id in run["players"]["players-id-set"]:
                  new_wr_holder.append(id)
          old_wr_holder = category_holder[f"{category_id}"]["previous-wr-holder"]
          if new_wr_holder != old_wr_holder:
            for id in new_wr_holder:
              if id not in current_history:
                current_history[f"{id}"] = {}
                current_history[f"{id}"]["name"] = player_list_simplify[f"{id}"]["name"]
                current_history[f"{id}"]["count"] = 1
                current_history[f"{id}"]["high"] = 1
              else:
                current_history[f"{id}"]["count"] += 1
                if current_history[f"{id}"]["high"] < current_history[f"{id}"]["count"]:
                  current_history[f"{id}"]["high"] = current_history[f"{id}"]["count"]
                if current_history[f"{id}"]["high"] >= MINIMUN_WR_REQUIREMENT:
                  list_of_approved.add(id)

              if id not in deprecated_process:
                deprecated_process[f"{id}"] = {
                  "gain" : [],
                  "lose" : [],
                  "count" : 0,
                  "total" : 0
                }
              deprecated_process[f"{id}"]["gain"].append(f"({player_list_simplify[f"{id}"]["name"]} gains {active_run["run-in-format"]} | {active_run["link"]})")
              deprecated_process[f"{id}"]["count"] = current_history[f"{id}"]["count"]
              deprecated_process[f"{id}"]["total"] += 1              

            for id in old_wr_holder:
              current_history[f"{id}"]["count"] -= 1

              if id not in deprecated_process:
                deprecated_process[f"{id}"] = {
                  "gain" : [],
                  "lose" : [],
                  "count" : 0,
                  "total" : 0
                }
              
              deprecated_process[f"{id}"]["lose"].append(f"({player_list_simplify[f"{id}"]["name"]} loses {active_run["run-in-format"]} | {active_run["link"]})")
              deprecated_process[f"{id}"]["count"] = current_history[f"{id}"]["count"]
              deprecated_process[f"{id}"]["total"] -= 1  

          category_holder[f"{category_id}"]["runs"] = category_runs
          category_holder[f"{category_id}"]["previous-wr-holder"] = new_wr_holder

      history_changelog += f"{current_date}: \n"
      for id in deprecated_process:
        history_changelog += f" - {player_list_simplify[f"{id}"]["name"]}:{deprecated_process[f"{id}"]["count"]}"  
        if deprecated_process[f"{id}"]["total"] > 0:
          history_changelog += f" (+{deprecated_process[f"{id}"]["total"]})\n"
        elif deprecated_process[f"{id}"]["total"] < 0:
          history_changelog += f" ({deprecated_process[f"{id}"]["total"]})\n"
        else:
          history_changelog += " (0)\n"

        for gain in deprecated_process[f"{id}"]["gain"]:
          history_changelog += f"  {gain}\n"
        for lose in deprecated_process[f"{id}"]["lose"]:
          history_changelog += f"  {lose}\n"

      active_run_list = deepcopy(filler_runs)
      dep_date_index += 1

    if PRINT_HISTORY_PROGRESS_TO_TERMINAL:
      try:
        print(f"{current_date} | {run_index + 1}/{len(valid_reworked_runs)} | active:{len(active_run_list)} at {date_of_interest[dep_date_index]} ({dep_date_index}) ||")
      except:
        print(f"{current_date} | {run_index + 1}/{len(valid_reworked_runs)} | active:{len(active_run_list)} at {NOW_DATE.replace(microsecond=0)} ({len(date_of_interest)}) ||")

    if previous_history != current_history:
      history_holder[f"{current_date}"] = deepcopy(current_history)
      previous_history = deepcopy(current_history)

  with open("z-historychangelog.txt", "w") as f:
    f.write(history_changelog)
  return history_holder, list(list_of_approved)
 
def main():

  reworked_list = rework_runs_and_players_data()
  print("finished reworking on runs and players ||", time.perf_counter() - start)
  current_data = get_current_data(reworked=reworked_list)
  print("finished getting current data ||", time.perf_counter() - start)
  wr_history = get_world_record_count_overtime(reworked=reworked_list)  
  print("finished getting wr count in history data ||", time.perf_counter() - start)
  return reworked_list, current_data, wr_history

#main()
