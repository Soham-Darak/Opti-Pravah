import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

def generate_traffic_data(num_records=50000):
    start_time = datetime.now() - timedelta(days=30)
    
    data = []
    intersections = [f'INT_{i:03d}' for i in range(1, 21)]  # 20 intersections
    weathers = ['Clear', 'Rainy', 'Foggy']
    
    for i in range(num_records):
        timestamp = start_time + timedelta(minutes=i*5)  # 5 min intervals
        intersection_id = random.choice(intersections)
        weather = random.choices(weathers, weights=[0.7, 0.2, 0.1])[0]
        emergency_vehicle = np.random.choice([0, 1], p=[0.98, 0.02])
        
        # Base values
        vehicle_count = random.randint(5, 150)
        avg_speed = random.randint(10, 60) # km/h
        
        # Adjustments based on weather
        if weather in ['Rainy', 'Foggy']:
            vehicle_count = int(vehicle_count * 0.9)
            avg_speed = int(avg_speed * 0.6)
            
        # Determine congestion level
        # High vehicle count and low speed -> higher congestion
        congestion_score = vehicle_count / max(1, avg_speed)
        
        # Rain/Fog increases congestion probability
        if weather != 'Clear':
            congestion_score *= 1.3
            
        if congestion_score > 3.0:
            congestion_level = 'High'
        elif congestion_score > 1.0:
            congestion_level = 'Medium'
        else:
            congestion_level = 'Low'
            
        signal_time_current = random.randint(30, 90) # current green light time in seconds
        
        # Target calculation (Optimal signal time)
        # Emergency vehicle = max signal time required
        if emergency_vehicle == 1:
            optimal_signal_time = 120
        else:
            if congestion_level == 'High':
                optimal_signal_time = random.randint(90, 120)
            elif congestion_level == 'Medium':
                optimal_signal_time = random.randint(60, 90)
            else:
                optimal_signal_time = random.randint(30, 60)
                
        data.append({
            'timestamp': timestamp,
            'intersection_id': intersection_id,
            'vehicle_count': vehicle_count,
            'avg_speed': avg_speed,
            'congestion_level': congestion_level,
            'weather': weather,
            'emergency_vehicle_present': emergency_vehicle,
            'signal_time_current': signal_time_current,
            'optimal_signal_time': optimal_signal_time
        })
        
    df = pd.DataFrame(data)
    
    # Save dataset
    output_dir = os.path.join('backend', 'data', 'raw')
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'traffic_data.csv')
    
    df.to_csv(output_path, index=False)
    print(f"Dataset generated successfully! ({num_records} rows)")
    print(f"Saved to: {output_path}")

if __name__ == "__main__":
    generate_traffic_data()