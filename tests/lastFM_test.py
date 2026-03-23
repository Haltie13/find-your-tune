import os
import requests
import time
import json

# Fetching API Key from environment variables
LASTFM_API_KEY = os.environ.get("music_lastfm_key")
USER_AGENT = "music_embedding_app"

def get_top_tracks(limit=10, page=1):
    if not LASTFM_API_KEY:
        print("Error: 'music_lastfm_key' environment variable is empty!")
        return []

    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        'method': 'chart.gettoptracks',
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': limit,
        'page': page
    }
    headers = {'User-Agent': USER_AGENT}
    
    response = requests.get(url, params=params, headers=headers)
    try:
        return response.json().get('tracks', {}).get('track', [])
    except Exception as e:
        print(f"JSON Parsing Error: {e}")
        return []

def get_track_tags(artist, track):
    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        'method': 'track.gettoptags',
        'artist': artist,
        'track': track,
        'api_key': LASTFM_API_KEY,
        'format': 'json'
    }
    headers = {'User-Agent': USER_AGENT}
    try:
        response = requests.get(url, params=params, headers=headers)
        tags_data = response.json().get('toptags', {}).get('tag', [])
        return [tag['name'] for tag in tags_data[:5]]
    except:
        return []

def create_local_dataset(count=20):
    dataset = []
    print(f"Fetching {count} tracks from Last.fm...")
    
    tracks = get_top_tracks(limit=count)
    
    for t in tracks:
        artist = t['artist']['name']
        title = t['name']
        tags = get_track_tags(artist, title)
        
        # Creating the string for future embedding
        full_description = f"Track: {title}, Artist: {artist}, Genres/Tags: {'-'.join(tags)}"
        
        record = {
            "title": title,
            "artist": artist,
            "tags": tags,
            "embedding_text": full_description
        }
        dataset.append(record)
        print(f"Processed: {artist} - {title}")
        time.sleep(0.01) # API Rate limiting

    # Saving to JSON file
    with open("music_data.json", "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=4, ensure_ascii=False)
    
    return dataset

if __name__ == "__main__":

    # Fetching 5 sample tracks
    my_data = create_local_dataset(count=10)
    
    for i, item in enumerate(my_data, 1):
        print(f"\nRecord #{i}")
        print(f"Title:  {item['title']}")
        print(f"Artist: {item['artist']}")
        print(f"Embedding text: \n   > \"{item['embedding_text']}\"")