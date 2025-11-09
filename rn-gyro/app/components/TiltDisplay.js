import React from 'react';
import { View, Text, StyleSheet } from 'react-native';

// Only display the beta angle as requested
const TiltDisplay = ({ beta = 0 }) => {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Tilt (Beta)</Text>
      <Text style={styles.angle}>Beta: {Number(beta).toFixed(1)}°</Text>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
  },
  angle: {
    fontSize: 18,
  },
});

export default TiltDisplay;