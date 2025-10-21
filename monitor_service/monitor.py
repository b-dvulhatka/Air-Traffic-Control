import redis
import json

REDIS_HOST = "localhost"
REDIS_PORT = 6379
POSITION_CHANNEL = "atc_positions" 

def main():
    print("--- ATC Monitor Service Started ---")
    print(f"Connecting to Redis at {REDIS_HOST}:{REDIS_PORT}")
    print(f"Subscribing to channel: {POSITION_CHANNEL}")
    
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    p = r.pubsub()
    
    p.subscribe(POSITION_CHANNEL)
    
    for message in p.listen():
        if message['type'] == 'message':
            
            data = json.loads(message['data'])
            
            print(f"[Radar] > {data['callsign']} | ALT: {data['altitude']}ft | POS: ({data['lat']}, {data['lon']})")

if __name__ == "__main__":
    main()