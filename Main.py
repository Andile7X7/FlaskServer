import numpy as np
import pandas as pd
import requests
import json
import matplotlib.pyplot as plt
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
import os



app = Flask(__name__)
CORS(app)

load_dotenv()

API_KEY = os.getenv("MY_API_KEY")


def TotalGoals(TeamName,data):

    totalgoals = 0
    MatchDayList = []
    GoalsList = []
    x=0
    for i in data['matches']:
        if(i['homeTeam']['name'] == TeamName):
            totalgoals = totalgoals + i['score']['fullTime']['home']
            x=x+1
            MatchDayList.append(x)
            GoalsList.append(totalgoals)
        else:
            totalgoals = totalgoals + i['score']['fullTime']['away']
            x=x+1
            MatchDayList.append(x)
            GoalsList.append(totalgoals)
    return {
        "TotalGoals":totalgoals,
        "GoalList": GoalsList,
        "MatchDayList":MatchDayList
    }


#GOALS CONCEDED
def GoalsConceded(TeamName,data):


    GoalsConceded = 0
    MatchDayList = []
    ConcededList = []
    x=0
    for i in data['matches']:
        if(i['homeTeam']['name'] == TeamName):
            GoalsConceded = GoalsConceded + i['score']['fullTime']['away']
            x=x+1
            MatchDayList.append(x)
            ConcededList.append(GoalsConceded)
        else:
            GoalsConceded = GoalsConceded + i['score']['fullTime']['home']
            x=x+1
            MatchDayList.append(x)
            ConcededList.append(GoalsConceded)
    return {
        "GoalsConceded":GoalsConceded,
        "GoalList": ConcededList,
        "MatchDayList":MatchDayList
    }


#CleanSheets

def CleanSheets(TeamName,data):

    Cleansheets = 0
    for i in data['matches']:
        if(i['homeTeam']['name'] == TeamName):
            if(i['score']['fullTime']['away'] == 0):
                 Cleansheets = Cleansheets + 1
        else:
            if(i['score']['fullTime']['home'] == 0):
                 Cleansheets = Cleansheets + 1
    return {
        "CleanSheets":Cleansheets,
    }


#WIN/LOSE/DRAW RATES
def Rates(data):


    winRate = round(((data['resultSet']['wins'] / data['resultSet']['played']) * 100),2)
    lossRate = round(((data['resultSet']['losses'] / data['resultSet']['played']) * 100),2)
    drawRate = round(((data['resultSet']['draws'] / data['resultSet']['played']) * 100),2)
    return  {
        "WinRate":winRate,
        'LossRate':lossRate,
        'drawRate': drawRate
    }

def CallAll(TeamName,data):

    return {
        'TotalGoals': TotalGoals(TeamName,data),
        'GoalsConceded': GoalsConceded(TeamName,data),
        'CleanSheets': CleanSheets(TeamName,data),
        'Rates': Rates(data)
    }
def Compare(data1,teamName1,data2,teamName2):
    CleanSheets1 = CleanSheets(teamName1,data1)
    CleanSheets2 = CleanSheets(teamName2,data2)
    GoalsConceded1 = GoalsConceded(teamName1,data1)
    GoalsConceded2 = GoalsConceded(teamName2,data2)
    GoalsScored1 = TotalGoals(teamName1,data1)
    GoalsScored2 = TotalGoals(teamName2,data2)
    Rates1 = Rates(data1)
    Rates2 = Rates(data2)


    return {
        'CleanSheets1':CleanSheets1,
        'CleanSheets2':CleanSheets2,
        'GoalsConceded1':GoalsConceded1,
        'GoalsConceded2':GoalsConceded2,
        'GoalsScored1':GoalsScored1,
        'GoalsScored2':GoalsScored2,
        'Rates1':Rates1,
        'Rates2':Rates2
    }

@app.route('/CompareTeams', methods=['POST'])
def CallCompare():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No JSON body"}), 400
    id1 = data.get('id1')
    id2 = data.get('id2')
    teamName1 = data.get('teamName1')
    teamName2 = data.get('teamName2')

    if not id1 or not id2:
        return jsonify({'error':'missind id'}), 400

    url = f'https://api.football-data.org/v4/teams/{id1}/matches?competitions=PL&season=2023'
    url2 = f'https://api.football-data.org/v4/teams/{id2}/matches?competitions=PL&season=2023'
    headers = {"X-Auth-Token": API_KEY}

    response = requests.get(url, headers=headers)
    respone2 = requests.get(url2, headers=headers)

    if response.status_code == 200:
        teamdata1 = response.json()
        if respone2.status_code == 200:
            teamdata2 = respone2.json()
    else:
        print("ERROR")
    return jsonify(Compare(teamdata1,teamName1,teamdata2,teamName2))




@app.route('/CallAll', methods=['POST'])
def GetData():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "No JSON body"}), 400

    teamId = data.get('teamId')
    teamName = data.get('teamName')

    if not teamId or not teamName:
        return jsonify({"error": "Missing teamId or teamName"}), 400

    data = request.get_json()
    teamId = data.get('teamId')
    teamName = data.get('teamName')

    url = f'https://api.football-data.org/v4/teams/{teamId}/matches?competitions=PL&season=2023'
    headers = {"X-Auth-Token": API_KEY}

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        teamdata = response.json()
        # with open("Team_Mathches.json",'w') as File:
        #     json.dump(data, File ,indent=4)
    else:
        print('ERROR')
    return jsonify(CallAll(teamName,teamdata))

if __name__ == '__main__':
    app.run(debug=True)