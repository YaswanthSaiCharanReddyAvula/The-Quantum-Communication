"""
BB84 Quantum Key Distribution Protocol Implementation

This module implements the BB84 protocol for quantum key distribution,
including Alice's key generation, Bob's measurement, Eve's eavesdropping,
and QBER (Quantum Bit Error Rate) calculation.
"""

import numpy as np
import random
from typing import Tuple, List, Dict, Optional
from dataclasses import dataclass


@dataclass
class QubitState:
    """Represents a qubit state with basis and value"""
    basis: str  # 'Z' (computational) or 'X' (Hadamard)
    value: int  # 0 or 1
    state_vector: np.ndarray  # Actual quantum state vector


class BB84Protocol:
    """
    BB84 Protocol Implementation
    
    The BB84 protocol is a quantum key distribution protocol that allows
    two parties (Alice and Bob) to establish a shared secret key while
    detecting any eavesdropping attempts by Eve.
    """
    
    def __init__(self):
        self.alice_bases = []
        self.alice_bits = []
        self.bob_bases = []
        self.bob_bits = []
        self.eve_bases = []
        self.eve_bits = []
        self.raw_key = []
        self.final_key = []
        self.qber = 0.0
        self.key_rate = 0.0
        self.channel_error_rate = 0.0  # Probability of bit flip due to noise
        self.channel_noise_model = 'bit_flip'  # 'bit_flip' or 'depolarizing'
        
    def generate_qubit(self, basis: str, value: int) -> QubitState:
        """
        Generate a qubit in the specified basis and value
        
        Args:
            basis: 'Z' for computational basis, 'X' for Hadamard basis
            value: 0 or 1
            
        Returns:
            QubitState object representing the qubit
        """
        if basis == 'Z':
            # Computational basis: |0⟩ = [1, 0], |1⟩ = [0, 1]
            if value == 0:
                state_vector = np.array([1, 0])
            else:
                state_vector = np.array([0, 1])
        else:  # basis == 'X'
            # Hadamard basis: |+⟩ = [1/√2, 1/√2], |-⟩ = [1/√2, -1/√2]
            if value == 0:
                state_vector = np.array([1/np.sqrt(2), 1/np.sqrt(2)])
            else:
                state_vector = np.array([1/np.sqrt(2), -1/np.sqrt(2)])
                
        return QubitState(basis, value, state_vector)
    
    def measure_qubit(self, qubit: QubitState, basis: str) -> int:
        """
        Measure a qubit in the specified basis
        
        Args:
            qubit: QubitState to measure
            basis: Basis to measure in ('Z' or 'X')
            
        Returns:
            Measurement result (0 or 1)
        """
        if qubit.basis == basis:
            # Same basis: measurement gives the original value (before noise)
            result = qubit.value
        else:
            # Different basis: measurement gives random result
            result = random.randint(0, 1)
        # Apply channel noise according to selected model
        if self.channel_noise_model == 'bit_flip':
            # Flip the classical result with probability p
            if random.random() < self.channel_error_rate:
                result = 1 - result
        elif self.channel_noise_model == 'depolarizing':
            # With probability p, state becomes maximally mixed -> measurement is random
            if random.random() < self.channel_error_rate:
                result = random.randint(0, 1)
        return result
    
    def alice_generate_key(self, num_qubits: int) -> Tuple[List[str], List[int]]:
        """
        Alice generates random bases and bits for key generation
        
        Args:
            num_qubits: Number of qubits to generate
            
        Returns:
            Tuple of (bases, bits)
        """
        bases = [random.choice(['Z', 'X']) for _ in range(num_qubits)]
        bits = [random.randint(0, 1) for _ in range(num_qubits)]
        
        self.alice_bases = bases
        self.alice_bits = bits
        
        return bases, bits
    
    def bob_measure_key(self, alice_qubits: List[QubitState]) -> Tuple[List[str], List[int]]:
        """
        Bob measures Alice's qubits in randomly chosen bases
        
        Args:
            alice_qubits: List of qubits sent by Alice
            
        Returns:
            Tuple of (bases, measurement_results)
        """
        bases = [random.choice(['Z', 'X']) for _ in range(len(alice_qubits))]
        bits = []
        
        for i, qubit in enumerate(alice_qubits):
            measured_bit = self.measure_qubit(qubit, bases[i])
            bits.append(measured_bit)
            
        self.bob_bases = bases
        self.bob_bits = bits
        
        return bases, bits
    
    def eve_eavesdrop(self, alice_qubits: List[QubitState]) -> List[QubitState]:
        """
        Eve intercepts and measures Alice's qubits, then sends new qubits to Bob
        
        Args:
            alice_qubits: Original qubits from Alice
            
        Returns:
            New qubits (potentially disturbed) to send to Bob
        """
        eve_qubits = []
        self.eve_bases = []
        self.eve_bits = []
        
        for qubit in alice_qubits:
            # Eve measures in random basis
            eve_basis = random.choice(['Z', 'X'])
            eve_bit = self.measure_qubit(qubit, eve_basis)
            
            # Eve creates new qubit based on her measurement
            new_qubit = self.generate_qubit(eve_basis, eve_bit)
            
            eve_qubits.append(new_qubit)
            self.eve_bases.append(eve_basis)
            self.eve_bits.append(eve_bit)
            
        return eve_qubits
    
    def sift_key(self) -> Tuple[List[int], List[int]]:
        """
        Sift the key by keeping only bits where Alice and Bob used the same basis
        
        Returns:
            Tuple of (alice_sifted_bits, bob_sifted_bits)
        """
        alice_sifted = []
        bob_sifted = []
        
        for i in range(len(self.alice_bases)):
            if self.alice_bases[i] == self.bob_bases[i]:
                alice_sifted.append(self.alice_bits[i])
                bob_sifted.append(self.bob_bits[i])
                
        self.raw_key = (alice_sifted, bob_sifted)
        return alice_sifted, bob_sifted
    
    def calculate_qber(self) -> float:
        """
        Calculate Quantum Bit Error Rate between Alice and Bob's sifted keys
        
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
        Estimate the final key rate after error correction and privacy amplification
        
        Returns:
            Final key rate as a percentage of raw key
        """
        if not self.raw_key:
            return 0.0
            
        # Simple estimation: key rate decreases with QBER
        # In practice, this would involve more complex calculations
        raw_key_length = len(self.raw_key[0])
        
        if self.qber < 11:  # BB84 threshold
            # Conservative estimate: keep ~50% after error correction and privacy amplification
            self.key_rate = 0.5
        else:
            # High QBER: key rate drops significantly
            self.key_rate = max(0.0, 0.5 * (1 - self.qber / 100))
            
        return self.key_rate

    def _apply_detector_noise(self, bits: List[int], efficiency: float) -> List[int]:
        """
        Simulate detector inefficiency by randomly dropping some measurements
        
        Args:
            bits: List of measured bits
            efficiency: Detector efficiency (0.0 to 1.0)
            
        Returns:
            List of bits with some measurements dropped (replaced with None)
        """
        noisy_bits = []
        for bit in bits:
            if random.random() < efficiency:
                noisy_bits.append(bit)
            else:
                noisy_bits.append(None)  # Detector failed to detect
        return noisy_bits

    def _apply_dark_counts(self, bits: List[int], dark_rate: float) -> List[int]:
        """
        Simulate dark counts (false detections when no photon present)
        
        Args:
            bits: List of measured bits
            dark_rate: Probability of dark count per measurement
            
        Returns:
            List of bits with potential false detections
        """
        noisy_bits = []
        for bit in bits:
            if bit is None:  # No photon detected
                if random.random() < dark_rate:
                    # Dark count occurred
                    noisy_bits.append(random.randint(0, 1))
                else:
                    noisy_bits.append(None)
            else:
                noisy_bits.append(bit)
        return noisy_bits

    def _apply_timing_jitter(self, bits: List[int], jitter_rate: float) -> List[int]:
        """
        Simulate timing jitter in measurements
        
        Args:
            bits: List of measured bits
            jitter_rate: Probability of timing error
            
        Returns:
            List of bits with potential timing errors
        """
        noisy_bits = []
        for bit in bits:
            if bit is not None and random.random() < jitter_rate:
                # Timing error causes bit flip
                noisy_bits.append(1 - bit)
            else:
                noisy_bits.append(bit)
        return noisy_bits

    def _sift_with_detection(self, alice_bases: List[str], alice_bits: List[int], 
                             bob_bases: List[str], bob_bits: List[int]) -> Tuple[List[int], List[int]]:
        """
        Sift key considering both basis matching and successful detection
        """
        alice_sifted = []
        bob_sifted = []
        
        for i in range(len(alice_bases)):
            # Only keep bits where bases match AND Bob successfully detected
            if (alice_bases[i] == bob_bases[i] and bob_bits[i] is not None):
                alice_sifted.append(alice_bits[i])
                bob_sifted.append(bob_bits[i])
        
        self.raw_key = (alice_sifted, bob_sifted)
        return alice_sifted, bob_sifted

    def _calculate_enhanced_qber(self, alice_bits: List[int], bob_bits: List[int]) -> float:
        """
        Calculate QBER with enhanced error detection
        """
        if not alice_bits or len(alice_bits) == 0:
            return 0.0
            
        errors = sum(1 for a, b in zip(alice_bits, bob_bits) if a != b)
        total_bits = len(alice_bits)
        
        self.qber = (errors / total_bits) * 100
        return self.qber

    def _estimate_realistic_key_rate(self, qber: float, efficiency: float, dark_rate: float) -> float:
        """
        Estimate key rate considering realistic factors
        """
        if qber >= 11:  # BB84 threshold
            return 0.0
        
        # Base key rate from QBER
        base_rate = 0.5 * (1 - qber / 100)
        
        # Efficiency penalty
        efficiency_penalty = efficiency
        
        # Dark count penalty (reduces security)
        dark_count_penalty = max(0.1, 1 - dark_rate * 10)
        
        # Combined realistic key rate
        realistic_rate = base_rate * efficiency_penalty * dark_count_penalty
        
        return max(0.0, realistic_rate)

    def _generate_final_key(self, alice_bits: List[int], bob_bits: List[int], key_rate: float) -> Tuple[int, List[int]]:
        """
        Generate final key after reconciliation and privacy amplification
        """
        # Find positions where Alice and Bob agree
        agreed_positions = [i for i, (a, b) in enumerate(zip(alice_bits, bob_bits)) if a == b]
        agreed_alice_bits = [alice_bits[i] for i in agreed_positions]
        agreed_bob_bits = [bob_bits[i] for i in agreed_positions]
        
        # Apply privacy amplification
        final_key_length = int(len(agreed_alice_bits) * key_rate)
        self.final_key = agreed_alice_bits[:final_key_length]
        bob_final_key = agreed_bob_bits[:final_key_length]
        
        return final_key_length, bob_final_key

    def run_protocol(self, num_qubits: int, eve_present: bool = False, 
                     channel_error_rate: float = 0.0, 
                     channel_noise_model: str = 'bit_flip',
                     detector_efficiency: float = 0.8,
                     dark_count_rate: float = 0.001,
                     timing_jitter: float = 0.01) -> Dict:
        """
        Enhanced BB84 protocol with realistic detector imperfections
        
        Args:
            num_qubits: Number of qubits to use
            eve_present: Whether Eve is eavesdropping
            channel_error_rate: Probability of bit flip due to channel noise
            channel_noise_model: 'bit_flip' or 'depolarizing'
            detector_efficiency: Detector efficiency (0.0 to 1.0)
            dark_count_rate: Probability of dark count per measurement
            timing_jitter: Probability of timing error
            
        Returns:
            Dictionary with enhanced protocol results
        """
        # Configure all noise parameters
        self.channel_error_rate = max(0.0, min(1.0, channel_error_rate))
        self.channel_noise_model = channel_noise_model if channel_noise_model in ['bit_flip', 'depolarizing'] else 'bit_flip'
        
        # Validate detector parameters
        detector_efficiency = max(0.0, min(1.0, detector_efficiency))
        dark_count_rate = max(0.0, min(1.0, dark_count_rate))
        timing_jitter = max(0.0, min(1.0, timing_jitter))

        # Step 1: Alice generates key
        alice_bases, alice_bits = self.alice_generate_key(num_qubits)
        alice_qubits = [self.generate_qubit(basis, bit) for basis, bit in zip(alice_bases, alice_bits)]
        
        # Step 2: Eve eavesdrops (if present)
        if eve_present:
            alice_qubits = self.eve_eavesdrop(alice_qubits)
        
        # Step 3: Bob measures
        bob_bases, bob_bits = self.bob_measure_key(alice_qubits)
        
        # Step 4: Apply realistic detector noise
        if detector_efficiency < 1.0:
            bob_bits = self._apply_detector_noise(bob_bits, detector_efficiency)
        
        if dark_count_rate > 0:
            bob_bits = self._apply_dark_counts(bob_bits, dark_count_rate)
        
        if timing_jitter > 0:
            bob_bits = self._apply_timing_jitter(bob_bits, timing_jitter)
        
        # Step 5: Sift key (only keep measurements where Bob detected something)
        alice_sifted, bob_sifted = self._sift_with_detection(alice_bases, alice_bits, bob_bases, bob_bits)
        
        # Step 6: Calculate enhanced QBER
        qber = self._calculate_enhanced_qber(alice_sifted, bob_sifted)
        
        # Step 7: Estimate key rate with realistic factors
        key_rate = self._estimate_realistic_key_rate(qber, detector_efficiency, dark_count_rate)
        
        # Step 8: Information reconciliation and privacy amplification
        final_key_length, bob_final_key = self._generate_final_key(alice_sifted, bob_sifted, key_rate)
        
        return {
            'num_qubits': num_qubits,
            'eve_present': eve_present,
            'channel_error_rate': self.channel_error_rate,
            'channel_noise_model': self.channel_noise_model,
            'detector_efficiency': detector_efficiency,
            'dark_count_rate': dark_count_rate,
            'timing_jitter': timing_jitter,
            'alice_bases': alice_bases,
            'alice_bits': alice_bits,
            'bob_bases': bob_bases,
            'bob_bits': bob_bits,
            'eve_bases': self.eve_bases if eve_present else None,
            'eve_bits': self.eve_bits if eve_present else None,
            'raw_key_length': len(alice_sifted),
            'final_key_length': final_key_length,
            'qber': qber,
            'key_rate': key_rate,
            'final_key': self.final_key,
            'bob_final_key': bob_final_key,
            'detection_rate': len([b for b in bob_bits if b is not None]) / len(bob_bits) * 100
        }
    
    def get_statistics(self) -> Dict:
        """Get current protocol statistics"""
        return {
            'qber': self.qber,
            'key_rate': self.key_rate,
            'raw_key_length': len(self.raw_key[0]) if self.raw_key else 0,
            'final_key_length': len(self.final_key)
        }

