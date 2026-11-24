RIDING_THRESHOLD = 0.5

def detect_riding(accel: float) -> bool:
    '''Decide based on IMU data wheter a ride is active or not. Returns a bool wheter it is a ride.'''
    if accel > RIDING_THRESHOLD:
        return True
    
    return False