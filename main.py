import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import requests
import os
from bs4 import BeautifulSoup

# TODO get/scrape the top 100 song by preferred date using billboard website.
with open("valid_date.json", "r") as f:
    valid_dates = f.read()

date = input("what year you would like to travel? YYYY-MM-DD\n")

while date not in valid_dates:
    print("please enter other day..")
    date = input("what year you would like to travel? YYYY-MM-DD\n")

URL = f"https://raw.githubusercontent.com/mhollingshead/billboard-hot-100/main/date/{date}.json"

response = requests.get(URL)
billboard_web_page = response.json()

data = billboard_web_page["data"]
title_list = [i["song"] for i in data]
# print(title_list)

# # didn't use BeautifulSoup, encounter an API response problem
# soup = BeautifulSoup(billboard_web_page, "html.parser")

SPOTIFY_CLIENT_ID = os.getenv("ENV_SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("ENV_SPOTIFY_CLIENT_SECRET")
SPOTIFY_REDIRECT_URI = "https://example.com"

scope = "playlist-modify-private"

# TODO Spotify Authorization using spotipy module.
sp = spotipy.SpotifyOAuth(client_id=SPOTIFY_CLIENT_ID, client_secret=SPOTIFY_CLIENT_SECRET,
                          redirect_uri=SPOTIFY_REDIRECT_URI, scope=scope)
# sp.get_access_token()

content = dict(sp.get_cached_token())
access_token = content["access_token"]
# print(content)

# TODO Client Credential Flow
auth_manager = SpotifyClientCredentials(client_id=SPOTIFY_CLIENT_ID, client_secret=SPOTIFY_CLIENT_SECRET)
sp = spotipy.Spotify(auth_manager=auth_manager)
details = sp.current_user()
user_id = details["id"]
# print(details)
# print(user_id)

# TODO Create Spotify playlist. Then get the Spotify playlist ID
playlist = sp.user_playlist_create(user=user_id, name=f"{date}-Time-Machine-Playlist", public=False,
                                   description="Create a playlist with TOP 100 song of preferred date. Enjoy!")
playlist_id = playlist["id"]
print("Creating playlist..")

# TODO Search track by its title and date.
year = date.split("-")[0]
track_uri_list = []
n = 0
for title in title_list:
    n += 1
    results = sp.search(q=f'track:{title}, year:{year}', type='track', limit=5)
    track_uri = results["tracks"]["items"][0]["uri"]
    track_uri_list.append(track_uri)
    print(f"{n}. {title} is added to playlist.")

# TODO add tracks to Spotify playlist by its uri
if track_uri_list:
    sp.playlist_add_items(playlist_id=playlist_id, items=track_uri_list)
    print("Tracks added to playlist!")

else:
    print("no tracks to add.")

print("Playlist created and tracks were added.")
