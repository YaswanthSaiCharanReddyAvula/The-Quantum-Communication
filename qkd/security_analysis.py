"""
Advanced Security Analysis for QKD Protocols

This module provides sophisticated security analysis tools for quantum key distribution,
including finite-key effects, privacy amplification, and various attack detection methods.
"""
import warnings
import numpy as np
import math
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import random


@dataclass
class SecurityParameters:
    """Security parameters for QKD analysis"""
    security_parameter: float = 1e-9      # Target security level
    privacy_parameter: float = 1e-9       # Privacy amplification parameter
    correctness_parameter: float = 1e-9   # Correctness parameter
    finite_key_factor: float = 1.0        # Finite key correction factor


class QKDSecurityAnalyzer:
    """
    Advanced security analysis for QKD protocols
    """
    
    def __init__(self, security_params: SecurityParameters = None):
        self.security_params = security_params or SecurityParameters()
        self.attack_history = []
        self.security_metrics = {}
        
    def analyze_finite_key_effects(self, raw_key_length: int, qber: float, 
                                  security_level: float = 1e-9) -> Dict:
        """
        Analyze the impact of finite key length on security
        
        Args:
            raw_key_length: Length of raw key
            qber: Quantum bit error rate
            security_level: Target security level
            
        Returns:
            Dictionary with finite key analysis results
        """
        # Finite key corrections based on Renner's security proof
        # ε_secret = ε_smooth + ε_EC + ε_PA + ε_sec
        
        # Smoothing error (quantum leftover hash lemma)
        smooth_error = math.sqrt(2 ** (-raw_key_length * 0.1))
        
        # Error correction error
        ec_error = math.exp(-raw_key_length * 0.01)
        
        # Privacy amplification error
        pa_error = math.exp(-raw_key_length * 0.005)
        
        # Security error
        sec_error = math.exp(-raw_key_length * 0.002)
        
        # Total security parameter
        total_security = smooth_error + ec_error + pa_error + sec_error
        
        # Finite key penalty on key rate
        security_level_safe = max(security_level, 1e-20)  # Prevent division by zero
        finite_key_penalty = max(0.1, 1 - math.log2(1/security_level_safe) / max(raw_key_length, 1))
        
        return {
            'raw_key_length': raw_key_length,
            'smooth_error': smooth_error,
            'ec_error': ec_error,
            'pa_error': pa_error,
            'sec_error': sec_error,
            'total_security': total_security,
            'finite_key_penalty': finite_key_penalty,
            'security_achieved': total_security <= security_level,
            'recommended_min_length': int(math.log2(1/security_level_safe) * 100)
        }
    
    def detect_photon_number_splitting_attack(self, qber_history: List[float], 
                                            key_rate_history: List[float]) -> Dict:
        """
        Detect potential photon number splitting attacks
        
        Args:
            qber_history: History of QBER values
            key_rate_history: History of key rates
            
        Returns:
            Dictionary with attack detection results
        """
        if len(qber_history) < 3:
            return {'attack_detected': False, 'confidence': 0.0, 'reason': 'Insufficient data'}
        
        # Calculate QBER variance
        qber_mean = np.mean(qber_history)
        qber_variance = np.var(qber_history)
        
        # Calculate key rate variance
        key_rate_mean = np.mean(key_rate_history)
        key_rate_variance = np.var(key_rate_history)
        
        # PNS attack indicators:
        # 1. Sudden QBER increase
        # 2. Key rate decrease
        # 3. High variance in measurements
        
        attack_indicators = []
        confidence = 0.0
        
        # Check for sudden QBER increase
        if len(qber_history) >= 2:
            qber_trend = qber_history[-1] - qber_history[0]
            if qber_trend > 2.0:  # 2% increase
                attack_indicators.append("QBER increasing trend")
                confidence += 0.3
        
        # Check for key rate decrease
        if len(key_rate_history) >= 2:
            key_rate_trend = key_rate_history[0] - key_rate_history[-1]
            if key_rate_trend > 0.1:  # 10% decrease
                attack_indicators.append("Key rate decreasing trend")
                confidence += 0.3
        
        # Check for high variance (inconsistent measurements)
        if qber_variance > 1.0:  # High QBER variance
            attack_indicators.append("High QBER variance")
            confidence += 0.2
        
        if key_rate_variance > 0.05:  # High key rate variance
            attack_indicators.append("High key rate variance")
            confidence += 0.2
        
        attack_detected = confidence > 0.5
        
        return {
            'attack_detected': attack_detected,
            'confidence': min(confidence, 1.0),
            'indicators': attack_indicators,
            'qber_trend': qber_history[-1] - qber_history[0] if len(qber_history) >= 2 else 0,
            'key_rate_trend': key_rate_history[0] - key_rate_history[-1] if len(key_rate_history) >= 2 else 0,
            'qber_variance': qber_variance,
            'key_rate_variance': key_rate_variance
        }
    
    def detect_intercept_resend_attack(self, qber: float, key_rate: float, 
                                     expected_qber: float = 0.0) -> Dict:
        """
        Detect intercept-resend attacks based on QBER analysis
        
        Args:
            qber: Observed QBER
            key_rate: Observed key rate
            expected_qber: Expected QBER without attack
            
        Returns:
            Dictionary with attack detection results
        """
        # Intercept-resend attack increases QBER to ~25% for BB84
        # This is because Eve measures in wrong basis 50% of the time
        # And when she resends, she sends wrong state 50% of the time
        
        attack_indicators = []
        confidence = 0.0
        
        # Check for QBER around 25% (characteristic of intercept-resend)
        if 20.0 <= qber <= 30.0:
            attack_indicators.append("QBER characteristic of intercept-resend attack")
            confidence += 0.4
        
        # Check for QBER significantly above expected
        if qber > expected_qber + 15.0:
            attack_indicators.append("QBER significantly above expected")
            confidence += 0.3
        
        # Check for key rate drop
        if key_rate < 0.2:  # Very low key rate
            attack_indicators.append("Very low key rate")
            confidence += 0.3
        
        attack_detected = confidence > 0.5
        
        return {
            'attack_detected': attack_detected,
            'confidence': min(confidence, 1.0),
            'indicators': attack_indicators,
            'qber_threshold': 25.0,
            'qber_deviation': qber - expected_qber
        }
    
    def analyze_privacy_amplification(self, raw_key_length: int, qber: float,
                                    security_level: float = 1e-9) -> Dict:
        """
        Analyze privacy amplification requirements
        
        Args:
            raw_key_length: Length of raw key
            qber: Quantum bit error rate
            security_level: Target security level
            
        Returns:
            Dictionary with privacy amplification analysis
        """
        # Calculate information leakage to Eve
        # For BB84, I(A:E) = h(QBER) where h is binary entropy
        
        def binary_entropy(p):
            if p == 0 or p == 1:
                return 0
            return -p * math.log2(p) - (1-p) * math.log2(1-p)
        
        # Information leakage to Eve
        qber_decimal = qber / 100.0
        info_leakage = binary_entropy(qber_decimal)
        
        # Required privacy amplification
        # Final key length = Raw key length - Information leakage - Security overhead
        
        # Security overhead (logarithmic in security parameter)
        security_overhead = math.log2(1/security_level)
        
        # Privacy amplification factor
        privacy_factor = max(0.0, 1 - info_leakage - security_overhead/raw_key_length)
        
        # Final secure key length
        final_key_length = int(raw_key_length * privacy_factor)
        
        return {
            'raw_key_length': raw_key_length,
            'qber': qber,
            'info_leakage': info_leakage,
            'security_overhead': security_overhead,
            'privacy_factor': privacy_factor,
            'final_key_length': final_key_length,
            'bits_discarded': raw_key_length - final_key_length,
            'efficiency': final_key_length / max(raw_key_length, 1)
        }
    
    def calculate_secure_key_rate(self, raw_key_rate: float, qber: float,
                                security_level: float = 1e-9) -> Dict:
        """
        Calculate secure key rate considering all security factors
        
        Args:
            raw_key_rate: Raw key generation rate
            qber: Quantum bit error rate
            security_level: Target security level
            
        Returns:
            Dictionary with secure key rate analysis
        """
        # Apply various security penalties
        
        # 1. QBER penalty (error correction)
        qber_penalty = max(0.0, 1 - qber / 100)
        
        # 2. Privacy amplification penalty
        privacy_penalty = max(0.1, 1 - qber / 50)  # Simplified
        
        # 3. Finite key penalty
        finite_key_penalty = 0.8  # Conservative estimate
        
        # 4. Security parameter penalty
        security_level_safe = max(security_level, 1e-20)  # Prevent division by zero
        security_penalty = 1 - math.log10(security_level_safe) / 10
        
        # Combined secure key rate
        secure_rate = raw_key_rate * qber_penalty * privacy_penalty * finite_key_penalty * security_penalty
        
        return {
            'raw_key_rate': raw_key_rate,
            'qber_penalty': qber_penalty,
            'privacy_penalty': privacy_penalty,
            'finite_key_penalty': finite_key_penalty,
            'security_penalty': security_penalty,
            'secure_key_rate': max(0.0, secure_rate),
            'total_efficiency': secure_rate / raw_key_rate if raw_key_rate > 0 else 0.0
        }
    
    def generate_security_report(self, protocol_results: Dict, 
                                qber_history: List[float] = None) -> Dict:
        """
        Generate comprehensive security report
        
        Args:
            protocol_results: Results from QKD protocol
            qber_history: History of QBER values
            
        Returns:
            Dictionary with comprehensive security analysis
        """
        raw_key_length = protocol_results.get('raw_key_length', 0)
        qber = protocol_results.get('qber', 0)
        key_rate = protocol_results.get('key_rate', 0)
        
        # Perform all security analyses
        finite_key_analysis = self.analyze_finite_key_effects(raw_key_length, qber)
        privacy_analysis = self.analyze_privacy_amplification(raw_key_length, qber)
        secure_rate_analysis = self.calculate_secure_key_rate(key_rate, qber)
        
        # Attack detection
        attack_detections = {}
        if qber_history:
            key_rate_history = [protocol_results.get('key_rate', 0)] * len(qber_history)
            attack_detections['pns_attack'] = self.detect_photon_number_splitting_attack(
                qber_history, key_rate_history
            )
            attack_detections['intercept_resend'] = self.detect_intercept_resend_attack(qber, key_rate)
        
        # Overall security assessment
        security_score = 0.0
        security_issues = []
        
        if qber < 11.0:
            security_score += 0.4
        else:
            security_issues.append("QBER above BB84 threshold")
        
        if finite_key_analysis['security_achieved']:
            security_score += 0.3
        else:
            security_issues.append("Security level not achieved")
        
        if privacy_analysis['efficiency'] > 0.5:
            security_score += 0.3
        else:
            security_issues.append("Low privacy amplification efficiency")
        
        # Check for attacks
        for attack_name, detection in attack_detections.items():
            if detection['attack_detected']:
                security_issues.append(f"{attack_name} detected")
                security_score *= 0.5  # Significant penalty for attacks
        
        return {
            'security_score': min(security_score, 1.0),
            'security_issues': security_issues,
            'finite_key_analysis': finite_key_analysis,
            'privacy_analysis': privacy_analysis,
            'secure_rate_analysis': secure_rate_analysis,
            'attack_detections': attack_detections,
            'recommendations': self._generate_recommendations(security_issues, protocol_results)
        }
    
    def _generate_recommendations(self, security_issues: List[str], 
                                 protocol_results: Dict) -> List[str]:
        """Generate security recommendations based on issues found"""
        recommendations = []
        
        qber = protocol_results.get('qber', 0)
        raw_key_length = protocol_results.get('raw_key_length', 0)
        
        if qber > 11.0:
            recommendations.append("QBER too high - check for eavesdropping or channel issues")
        
        if raw_key_length < 1000:
            recommendations.append("Increase key length for better finite-key security")
        
        if "pns_attack" in str(security_issues):
            recommendations.append("Consider decoy state protocol to prevent PNS attacks")
        
        if "intercept_resend" in str(security_issues):
            recommendations.append("Intercept-resend attack detected - abort key exchange")
        
        if not recommendations:
            recommendations.append("Protocol appears secure - continue with key exchange")
        
        return recommendations
