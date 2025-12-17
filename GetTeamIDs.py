import requests
import json

url = 'https://api.football-data.org/v4/competitions/PL/teams'
headers = {"X-Auth-Token": "80489c04a34a40cf99dc6acb013a92b9"}

response = requests.get(url, headers=headers)

if response.status_code == 200:
    data = response.json()
else:
    print("ERROR")

# print(json.dumps(data, indent=4))

teamData = []
for teams in data['teams']:

    teamData.append((teams['id'],teams['name'],teams['crest']))

print(teamData)

with open('TeamInfo.json','w') as File:
    json.dump(teamData, File, indent=4)