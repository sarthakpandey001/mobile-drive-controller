import React, { useState, useEffect, useRef } from 'react';
import { View, StyleSheet, TextInput, Button, Text, TouchableOpacity } from 'react-native';
import TiltDisplay from '../components/TiltDisplay';
import useGyroscope from '../hooks/useGyroscope';

const HomeScreen = () => {
  const rotations = useGyroscope();

  // WebSocket / UI state
  const [serverUrl, setServerUrl] = useState('ws://'); // user-entered socket server URL
  const [status, setStatus] = useState('disconnected');
  const wsRef = useRef(null);
  const lastSentRef = useRef(null);

  const isConnected = wsRef.current && wsRef.current.readyState === 1;

  // local control states for the big buttons
  const [acceleratePressed, setAcceleratePressed] = useState(false);
  const [brakePressed, setBrakePressed] = useState(false);
  const [spacePressed, setSpacePressed] = useState(false);

  const startConnection = () => {
    if (!serverUrl) return setStatus('invalid url');
    // close existing first
    if (wsRef.current) {
      try { wsRef.current.close(); } catch (e) {}
      wsRef.current = null;
    }

    setStatus('connecting');
    try {
      const ws = new WebSocket(serverUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        setStatus('connected');
      };

      ws.onerror = (err) => {
        console.warn('WebSocket error', err);
        setStatus('error');
      };

      ws.onclose = () => {
        setStatus('disconnected');
        wsRef.current = null;
      };

      ws.onmessage = (msg) => {
        // optional: handle server messages if needed
        // console.log('server:', msg.data);
      };
    } catch (err) {
      console.warn('Failed to create WebSocket', err);
      setStatus('error');
      wsRef.current = null;
    }
  };

  const stopConnection = () => {
    if (wsRef.current) {
      try { wsRef.current.close(); } catch (e) {}
      wsRef.current = null;
    }
    setStatus('disconnected');
  };

  // send rotations + brake/accelerate whenever they change (simple dedupe)
  useEffect(() => {
    const ws = wsRef.current;
    if (!ws || ws.readyState !== 1) return;

    const payload = {
      type: 'rotations',
      timestamp: Date.now(),
      alpha: rotations.alpha,
      beta: rotations.beta,
      gamma: rotations.gamma,
      accelerate: !!acceleratePressed,
      brake: !!brakePressed,
      space: !!spacePressed,
    };

    const json = JSON.stringify(payload);
    if (lastSentRef.current === json) return; // avoid duplicate sends
    lastSentRef.current = json;

    try {
      ws.send(json);
    } catch (err) {
      console.warn('Failed to send rotations/controls', err);
    }
  }, [rotations.beta, acceleratePressed, brakePressed, spacePressed]);


  // cleanup on unmount
  useEffect(() => {
    return () => {
      if (wsRef.current) {
        try { wsRef.current.close(); } catch (e) {}
        wsRef.current = null;
      }
    };
  }, []);

  return (
    <View style={styles.container}>
      {/* Top full-width Brake button */}
      <TouchableOpacity
        activeOpacity={0.8}
        style={[styles.bigButton, styles.brakeButton]}
        onPressIn={() => setBrakePressed(true)}
        onPressOut={() => setBrakePressed(false)}
      >
        <Text style={styles.bigButtonText}>BRAKE (S)</Text>
      </TouchableOpacity>

      {/* Spacebar button directly below Brake */}
      <TouchableOpacity
        activeOpacity={0.8}
        style={[styles.bigButton, styles.spaceButton]}
        onPressIn={() => setSpacePressed(true)}
        onPressOut={() => setSpacePressed(false)}
      >
        <Text style={styles.bigButtonText}>SPACEBAR (Space)</Text>
      </TouchableOpacity>

      <View style={styles.centerArea}>
        <View style={styles.controls}>
          <TextInput
            style={styles.input}
            value={serverUrl}
            onChangeText={setServerUrl}
            placeholder="ws://host:port (or wss://...)"
            autoCapitalize="none"
            autoCorrect={false}
          />
          <View style={styles.buttonRow}>
            <Button title={isConnected ? 'Stop' : 'Start'} onPress={isConnected ? stopConnection : startConnection} />
          </View>
          <Text style={styles.status}>Status: {status}</Text>
        </View>

      </View>

      <TiltDisplay beta={rotations.beta} />

      {/* Bottom full-width Accelerate button */}
      <TouchableOpacity
        activeOpacity={0.8}
        style={[styles.bigButton, styles.accelButton]}
        onPressIn={() => setAcceleratePressed(true)}
        onPressOut={() => setAcceleratePressed(false)}
      >
        <Text style={styles.bigButtonText}>ACCELERATE (W)</Text>
      </TouchableOpacity>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'space-between',
    alignItems: 'stretch',
  },
  controls: {
    width: '90%',
    marginBottom: 24,
  },
  centerArea: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 12,
  },
  bigButton: {
    height: 96,
    width: '100%',
    justifyContent: 'center',
    alignItems: 'center',
  },
  bigButtonText: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#fff',
  },
  brakeButton: {
    backgroundColor: '#cc0000',
  },
  accelButton: {
    backgroundColor: '#007700',
  },
  spaceButton: {
    backgroundColor: '#333333',
  },
  input: {
    height: 44,
    borderColor: '#ccc',
    borderWidth: 1,
    paddingHorizontal: 8,
    borderRadius: 4,
    marginBottom: 8,
    backgroundColor: '#fff',
  },
  buttonRow: {
    marginBottom: 6,
  },
  status: {
    marginTop: 4,
    color: '#333',
  },
});

export default HomeScreen;

// import React from 'react';
// import { View, StyleSheet } from 'react-native';
// import TiltDisplay from '../components/TiltDisplay';
// import useGyroscope from '../hooks/useGyroscope';

// const HomeScreen = () => {
//   const rotations = useGyroscope();

//   return (
//     <View style={styles.container}>
//       <TiltDisplay alpha={rotations.alpha} beta={rotations.beta} gamma={rotations.gamma} />
//     </View>
//   );
// };

// const styles = StyleSheet.create({
//   container: {
//     flex: 1,
//     justifyContent: 'center',
//     alignItems: 'center',
//   },
// });

// export default HomeScreen;