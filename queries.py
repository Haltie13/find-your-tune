import os
import requests
import time
import json
from pinecone import Pinecone

# Setup Keys from environment variables
LASTFM_API_KEY = os.environ.get("music_lastfm_key")
PINECONE_API_KEY = os.environ.get("music_pinecone_key")
USER_AGENT = "music_embedding_app"

# Initialize Pinecone client
pc = Pinecone(api_key=PINECONE_API_KEY)
index = pc.Index("llama-text-embed-v2-index") 

def get_track_details(artist, track):
    """Fetches up to 10 tags and the release year for a specific track."""
    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        'method': 'track.getInfo',
        'artist': artist,
        'track': track,
        'api_key': LASTFM_API_KEY,
        'format': 'json'
    }
    headers = {'User-Agent': USER_AGENT}
    try:
        response = requests.get(url, params=params, headers=headers).json()
        track_info = response.get('track', {})
        
        # Extract tags (top 10)
        tags_data = track_info.get('toptags', {}).get('tag', [])
        tags = [tag['name'] for tag in tags_data[:10]]
        
        # Extract year from the wiki 'published' field
        # Defaults to "Unknown" if data is missing
        year = "Unknown"
        wiki = track_info.get('wiki', {})
        if 'published' in wiki:
            # Typical format: "24 Jul 2020, 14:20" -> extracts "2020"
            year = wiki['published'].split(',')[0].strip().split()[-1]
            
        return tags, year
    except Exception:
        return [], "Unknown"

def fetch_and_upload_music(total_count=1000):
    all_records_for_json = []
    vectors_to_upsert = []
    
    print(f"Starting fetch of {total_count} tracks...")
    
    url = "http://ws.audioscrobbler.com/2.0/"
    params = {
        'method': 'chart.gettoptracks',
        'api_key': LASTFM_API_KEY,
        'format': 'json',
        'limit': total_count
    }
    
    try:
        top_tracks_response = requests.get(url, params=params, headers={'User-Agent': USER_AGENT}).json()
        tracks_list = top_tracks_response.get('tracks', {}).get('track', [])
    except Exception as e:
        print(f"Failed to fetch track list: {e}")
        return

    for i, t in enumerate(tracks_list):
        artist_name = t['artist']['name']
        track_name = t['name']
        tags, year = get_track_details(artist_name, track_name)
    
        full_description = f"Track: {track_name}, Artist: {artist_name}, Year: {year}, Genres/Tags: {'-'.join(tags)}"
        
        # local JSON file
        record_json = {
            "title": track_name,
            "artist": artist_name,
            "year": year,
            "tags": tags,
            "embedding_text": full_description
        }
        all_records_for_json.append(record_json)

        vectors_to_upsert.append({
            "id": f"track_{i}",
            "text": full_description,
            "title": track_name,   # Metadata 
            "artist": artist_name, # Metadata 
            "year": str(year)      # Metadata 
        })

        print(f"[{i+1}/{total_count}] Processed: {artist_name} - {track_name} ({year})")
        time.sleep(0.01) # Respect API rate limits

    index.upsert_records(namespace="music-namespace", records=vectors_to_upsert)

    # Save data locally
    with open("music_data_local_copy.json", "w", encoding="utf-8") as f:
        json.dump(all_records_for_json, f, indent=4, ensure_ascii=False)
    

if __name__ == "__main__":
    
    fetch_and_upload_music(50)