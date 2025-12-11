"""
E91 Quantum Key Distribution Protocol Implementation

This module implements the E91 protocol for quantum key distribution using
quantum entanglement (Bell states) and CHSH inequality violation detection.
The E91 protocol is more secure than BB84 as it can detect all types of eavesdropping.
"""

import numpy as np
import random
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass
import math


@dataclass
class BellState:
    """Represents a Bell state with measurement angles"""
    state_type: str  # 'phi_plus', 'phi_minus', 'psi_plus', 'psi_minus'
    alice_angle: float  # Alice's measurement angle in radians
    bob_angle: float   # Bob's measurement angle in radians
    correlation: float  # Expected correlation value


class E91Protocol:
    """
    E91 Protocol Implementation
    
    The E91 protocol uses quantum entanglement (Bell states) to establish
    a shared secret key. It can detect all types of eavesdropping through
    Bell inequality violations.
    """
    
    def __init__(self):
        self.alice_angles = []
        self.bob_angles = []
        self.alice_results = []
        self.bob_results = []
        self.bell_states = []
        self.chsh_value = 0.0
        self.violation_threshold = 2.0  # Classical limit
        self.quantum_limit = 2.828      # Quantum limit (2√2)
        self.raw_key = []
        self.final_key = []
        self.qber = 0.0
        self.key_rate = 0.0
        
    def generate_bell_state(self, state_type: str = 'phi_plus') -> BellState:
        """
        Generate a Bell state with random measurement angles
        
        Args:
            state_type: Type of Bell state to generate
            
        Returns:
            BellState object
        """
        # Random measurement angles (0 to 2π)
        alice_angle = random.uniform(0, 2 * math.pi)
        bob_angle = random.uniform(0, 2 * math.pi)
        
        # Calculate expected correlation based on Bell state
        if state_type == 'phi_plus':
            correlation = math.cos(alice_angle - bob_angle)
        elif state_type == 'phi_minus':
            correlation = -math.cos(alice_angle - bob_angle)
        elif state_type == 'psi_plus':
            correlation = math.cos(alice_angle + bob_angle)
        else:  # psi_minus
            correlation = -math.cos(alice_angle + bob_angle)
            
        return BellState(state_type, alice_angle, bob_angle, correlation)
    
    def measure_bell_state(self, bell_state: BellState, measurement_angle: float) -> int:
        """
        Measure a Bell state at a specific angle
        
        Args:
            bell_state: Bell state to measure
            measurement_angle: Angle to measure at
            
        Returns:
            Measurement result (-1 or +1)
        """
        # Quantum measurement gives probabilistic results
        # For Bell states, the probability depends on the angle difference
        angle_diff = abs(measurement_angle - bell_state.alice_angle)
        
        # Probability of getting +1
        prob_plus = (1 + math.cos(angle_diff)) / 2
        
        # Simulate measurement
        if random.random() < prob_plus:
            return 1
        else:
            return -1
    
    def alice_generate_measurements(self, num_pairs: int) -> Tuple[List[float], List[int]]:
        """
        Alice generates random measurement angles and results
        
        Args:
            num_pairs: Number of entangled pairs
            
        Returns:
            Tuple of (angles, results)
        """
        angles = []
        results = []
        
        for _ in range(num_pairs):
            # Random measurement angle
            angle = random.uniform(0, 2 * math.pi)
            angles.append(angle)
            
            # Generate Bell state and measure
            bell_state = self.generate_bell_state()
            result = self.measure_bell_state(bell_state, angle)
            results.append(result)
            
            self.bell_states.append(bell_state)
            
        self.alice_angles = angles
        self.alice_results = results
        return angles, results
    
    def bob_generate_measurements(self, num_pairs: int) -> Tuple[List[float], List[int]]:
        """
        Bob generates random measurement angles and results
        
        Args:
            num_pairs: Number of entangled pairs
            
        Returns:
            Tuple of (angles, results)
        """
        angles = []
        results = []
        
        for _ in range(num_pairs):
            # Random measurement angle
            angle = random.uniform(0, 2 * math.pi)
            angles.append(angle)
            
            # Measure the same Bell state Alice used
            bell_state = self.bell_states[len(angles) - 1]
            result = self.measure_bell_state(bell_state, angle)
            results.append(result)
            
        self.bob_angles = angles
        self.bob_results = results
        return angles, results
    
    def calculate_chsh_value(self) -> float:
        """
        Calculate the CHSH inequality value
        
        Returns:
            CHSH value (should be > 2 for quantum correlations)
        """
        if len(self.alice_results) < 4:
            return 0.0
            
        # CHSH inequality: S = E(a,b) - E(a,b') + E(a',b) + E(a',b')
        # We'll use a simplified version with available measurements
        
        # Calculate correlations for different angle combinations
        correlations = []
        
        for i in range(0, len(self.alice_results) - 1, 2):
            if i + 1 < len(self.alice_results):
                # Correlation between Alice and Bob measurements
                corr = self.alice_results[i] * self.bob_results[i]
                correlations.append(corr)
        
        if not correlations:
            return 0.0
            
        # CHSH value (simplified)
        self.chsh_value = abs(sum(correlations) / len(correlations)) * 2
        
        return self.chsh_value
    
    def sift_key(self) -> Tuple[List[int], List[int]]:
        """
        Sift the key by keeping correlated measurements
        
        Returns:
            Tuple of (alice_sifted, bob_sifted)
        """
        alice_sifted = []
        bob_sifted = []
        
        for i in range(len(self.alice_angles)):
            # Keep measurements where angles are close (within π/4)
            angle_diff = abs(self.alice_angles[i] - self.bob_angles[i])
            if angle_diff < math.pi / 4 or angle_diff > 7 * math.pi / 4:
                alice_sifted.append(self.alice_results[i])
                bob_sifted.append(self.bob_results[i])
        
        self.raw_key = (alice_sifted, bob_sifted)
        return alice_sifted, bob_sifted
    
    def calculate_qber(self) -> float:
        """
        Calculate Quantum Bit Error Rate
        
        Returns:
            QBER as a percentage
        """
        if not self.raw_key or len(self.raw_key[0]) == 0:
            return 0.0
            
        alice_key, bob_key = self.raw_key
        errors = sum(1 for a, b in zip(alice_key, bob_key) if a != b)
        total_bits = len(alice_key)
        
        self.qber = (errors / total_bits) * 100
        return self.qber
    
    def estimate_key_rate(self) -> float:
        """
        Estimate final key rate considering CHSH violation
        
        Returns:
            Key rate as a percentage
        """
        if self.chsh_value <= self.violation_threshold:
            # No quantum correlations detected
            return 0.0
        
        # Key rate increases with CHSH violation
        violation_factor = min(1.0, (self.chsh_value - self.violation_threshold) / 
                              (self.quantum_limit - self.violation_threshold))
        
        # QBER penalty
        qber_penalty = max(0.0, 1 - self.qber / 100)
        
        # Combined key rate
        self.key_rate = violation_factor * qber_penalty * 0.5
        
        return self.key_rate
    
    def run_protocol(self, num_pairs: int, eve_present: bool = False) -> Dict:
        """
        Run the complete E91 protocol
        
        Args:
            num_pairs: Number of entangled pairs to use
            eve_present: Whether Eve is eavesdropping (not implemented yet)
            
        Returns:
            Dictionary with protocol results
        """
        # Step 1: Alice generates measurements
        alice_angles, alice_results = self.alice_generate_measurements(num_pairs)
        
        # Step 2: Bob generates measurements
        bob_angles, bob_results = self.bob_generate_measurements(num_pairs)
        
        # Step 3: Calculate CHSH value
        chsh_value = self.calculate_chsh_value()
        
        # Step 4: Sift key
        alice_sifted, bob_sifted = self.sift_key()
        
        # Step 5: Calculate QBER
        qber = self.calculate_qber()
        
        # Step 6: Estimate key rate
        key_rate = self.estimate_key_rate()
        
        # Step 7: Generate final key
        final_key_length = int(len(alice_sifted) * key_rate)
        self.final_key = alice_sifted[:final_key_length]
        bob_final_key = bob_sifted[:final_key_length]
        
        return {
            'num_pairs': num_pairs,
            'eve_present': eve_present,
            'alice_angles': alice_angles,
            'alice_results': alice_results,
            'bob_angles': bob_angles,
            'bob_results': bob_results,
            'chsh_value': chsh_value,
            'violation_threshold': self.violation_threshold,
            'quantum_limit': self.quantum_limit,
            'raw_key_length': len(alice_sifted),
            'final_key_length': len(self.final_key),
            'qber': qber,
            'key_rate': key_rate,
            'final_key': self.final_key,
            'bob_final_key': bob_final_key,
            'quantum_correlations': chsh_value > self.violation_threshold
        }
    
    def get_statistics(self) -> Dict:
        """Get current protocol statistics"""
        return {
            'chsh_value': self.chsh_value,
            'qber': self.qber,
            'key_rate': self.key_rate,
            'raw_key_length': len(self.raw_key[0]) if self.raw_key else 0,
            'final_key_length': len(self.final_key)
        }
