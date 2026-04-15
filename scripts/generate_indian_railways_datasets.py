import os
import shutil
import pandas as pd
import numpy as np

def generate_datasets():
    base_dir = os.path.join("backend", "data", "raw")
    os.makedirs(base_dir, exist_ok=True)

    # 1. stations.csv
    stations_data = """station_id,station_name,latitude,longitude,zone
NGP,Nagpur,21.1458,79.0882,CR
WR,Wardha,20.7453,78.6022,CR
BD,Badnera,20.8614,77.7523,CR
AK,Akola,20.7002,77.0082,CR
BSL,Bhusawal,21.0455,75.8011,CR
MMR,Manmad,20.2532,74.4373,CR
NK,Nashik Road,19.9975,73.7898,CR
KYN,Kalyan,19.2403,73.1305,CR
CSMT,Mumbai CSMT,18.9402,72.8356,CR
ANG,Ahmednagar,19.0948,74.7480,CR
DD,Daund,18.4667,74.5833,CR
PUNE,Pune Junction,18.5204,73.8567,CR"""
    
    with open(os.path.join(base_dir, "stations.csv"), "w", encoding="utf-8") as f:
        f.write(stations_data)

    # 2. routes.csv
    routes_data = """source,destination,distance_km,max_speed
NGP,WR,75,110
WR,BD,85,110
BD,AK,100,105
AK,BSL,120,110
BSL,MMR,190,120
MMR,NK,110,120
NK,KYN,135,110
KYN,CSMT,54,90
MMR,ANG,140,110
ANG,DD,75,100
DD,PUNE,75,100"""

    with open(os.path.join(base_dir, "routes.csv"), "w", encoding="utf-8") as f:
        f.write(routes_data)
        
    # 3. trains.csv
    trains_data = """train_id,train_name,source,destination,train_type,max_speed,priority
T12139,Sewagram Express,NGP,CSMT,Superfast,110,3
T12105,Vidarbha Express,NGP,CSMT,Superfast,105,3
T12289,Nagpur Duronto,NGP,CSMT,Duronto,130,5
T12135,Pune Express,NGP,PUNE,Superfast,105,3
T11039,Maharashtra Express,NGP,PUNE,Mail,95,2
T17014,Devagiri Express,NGP,PUNE,Express,100,2
T90001,Freight Coal Line,BSL,KYN,Freight,75,1"""

    with open(os.path.join(base_dir, "trains.csv"), "w", encoding="utf-8") as f:
        f.write(trains_data)
        
    # 4. track_blocks.csv
    track_blocks_data = """block_id,from_station,to_station,capacity,headway_min
B1,NGP,WR,2,5
B2,WR,BD,2,5
B3,BD,AK,2,6
B4,AK,BSL,3,6
B5,BSL,MMR,3,7
B6,MMR,NK,2,6
B7,NK,KYN,2,5
B8,KYN,CSMT,4,4
B9,MMR,ANG,2,6
B10,ANG,DD,2,6
B11,DD,PUNE,3,5"""

    with open(os.path.join(base_dir, "track_blocks.csv"), "w", encoding="utf-8") as f:
        f.write(track_blocks_data)

    # 5. weather_events.csv
    weather_events_data = """station,season,weather_type,delay_min,delay_max,probability
NGP,summer,heat,2,10,0.3
BSL,summer,heat,3,12,0.35
MMR,monsoon,rain,5,40,0.5
NK,monsoon,heavy_rain,10,50,0.6
KYN,monsoon,coastal_rain,15,60,0.7
CSMT,monsoon,flooding,20,90,0.4
PUNE,monsoon,rain,5,35,0.5
NGP,winter,fog,10,45,0.4"""

    with open(os.path.join(base_dir, "weather_events.csv"), "w", encoding="utf-8") as f:
        f.write(weather_events_data)
        
    # 6. maintenance_windows.csv
    maintenance_windows_data = """section,start_hour,end_hour,delay_minutes
MMR-NK,01,04,20
NK-KYN,02,05,25
DD-PUNE,00,03,15"""

    with open(os.path.join(base_dir, "maintenance_windows.csv"), "w", encoding="utf-8") as f:
        f.write(maintenance_windows_data)

    # 7. traffic_data.csv
    traffic_data = """station,avg_daily_trains,congestion_level
NGP,180,0.6
BSL,220,0.75
MMR,250,0.8
KYN,350,0.95
CSMT,400,1.0
PUNE,300,0.85"""

    with open(os.path.join(base_dir, "traffic_data.csv"), "w", encoding="utf-8") as f:
        f.write(traffic_data)

    # 8. historical_delay_training.csv
    num_rows = 50000
    np.random.seed(42)
    
    train_ids = ["T12139", "T12105", "T12289", "T12135", "T11039", "T17014", "T90001"]
    weathers = ["clear", "rain", "heavy_rain", "fog", "heat"]
    weather_probs = [0.6, 0.2, 0.05, 0.05, 0.1]
    
    train_choices = np.random.choice(train_ids, size=num_rows)
    weather_choices = np.random.choice(weathers, p=weather_probs, size=num_rows)
    congestion_levels = np.random.uniform(0.1, 1.0, size=num_rows)
    maintenance_flags = np.random.choice([0, 1], p=[0.9, 0.1], size=num_rows)
    previous_delays = np.clip(np.random.normal(5, 10, size=num_rows), 0, None)
    
    # Calculate delay based on rules
    delays = previous_delays * 0.8  # base delay carries over
    
    # rain causes higher delays
    rain_mask = np.isin(weather_choices, ["rain", "heavy_rain", "fog"])
    delays[rain_mask] += np.random.uniform(10, 40, size=np.sum(rain_mask))
    
    # congestion increases delay
    delays += congestion_levels * np.random.uniform(5, 30, size=num_rows)
    
    # maintenance adds fixed delay
    delays[maintenance_flags == 1] += 20
    
    # freight trains delayed more than duronto
    freight_mask = train_choices == "T90001"
    duronto_mask = train_choices == "T12289"
    delays[freight_mask] += np.random.uniform(15, 60, size=np.sum(freight_mask))
    delays[duronto_mask] *= 0.5  # Duronto gets priority, less delay
    
    delays = np.round(delays, 1)
    
    df = pd.DataFrame({
        "train_id": train_choices,
        "weather": weather_choices,
        "congestion_level": np.round(congestion_levels, 2),
        "maintenance_flag": maintenance_flags,
        "previous_delay": np.round(previous_delays, 1),
        "delay_minutes": delays
    })
    
    df.to_csv(os.path.join(base_dir, "historical_delay_training.csv"), index=False)
    
    print("Successfully generated all Indian Railways datasets in backend/data/raw/")

def delete_duplicated_folders():
    # If the root 'data' folder exists and 'backend/data' exists, copy missing files over and delete 'data'
    root_data = "data"
    backend_data = os.path.join("backend", "data")
    
    if os.path.exists(root_data):
        print(f"Found duplicated '{root_data}' folder. Moving contents to '{backend_data}' and deleting '{root_data}'...")
        
        # Copy everything from root_data to backend_data without overwriting the newly created ones
        for root, dirs, files in os.walk(root_data):
            rel_path = os.path.relpath(root, root_data)
            dest_dir = os.path.join(backend_data, rel_path)
            os.makedirs(dest_dir, exist_ok=True)
            
            for file in files:
                src_file = os.path.join(root, file)
                dest_file = os.path.join(dest_dir, file)
                # If it doesn't already exist in backend (we just generated some raw/ files)
                if not os.path.exists(dest_file):
                    shutil.copy2(src_file, dest_file)
                    
        # Delete root data folder
        shutil.rmtree(root_data)
        print("Duplicated folders deleted.")

if __name__ == "__main__":
    generate_datasets()
    delete_duplicated_folders()
