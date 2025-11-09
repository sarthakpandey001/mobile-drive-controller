import { useEffect, useState } from 'react';
// import { Gyroscope } from 'expo-sensors';
import { DeviceMotion } from 'expo-sensors';

const useGyroscope = () => {
  const [rotation, setRotation] = useState({ alpha: 0, beta: 0, gamma: 0 });

  useEffect(() => {
    // Set update interval (in ms)
    DeviceMotion.setUpdateInterval(100);

    const subscription = DeviceMotion.addListener((data) => {
      if (data.rotation) {
        setRotation({
          alpha: (data.rotation.alpha * 180 / Math.PI), // Z-axis (0-360°, compass heading)
          beta: (data.rotation.beta * 180 / Math.PI),   // X-axis (-180 to 180°, front-back tilt)
          gamma: (data.rotation.gamma * 180 / Math.PI)  // Y-axis (-90 to 90°, left-right tilt)
        });
      }
    });

    return () => subscription.remove();
  }, []);

  return rotation;
};

export default useGyroscope;