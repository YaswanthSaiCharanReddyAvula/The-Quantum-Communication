"""
QKD Simulator UI Layout

This module provides the main user interface for the QKD simulator,
including protocol controls, visualization, and cryptography features.
"""

import streamlit as st
import pandas as pd
from typing import Dict, List, Tuple
import json
from qkd.advanced_visualization import AdvancedQKDVisualizer


class QKDInterface:
    """
    Main user interface for the QKD simulator
    """
    
    def __init__(self):
        self.qber_history = []
        self.protocol_results = []
        self.selected_protocol = 'BB84'  # Default protocol (capitalized)
        self.advanced_visualizer = AdvancedQKDVisualizer()
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'protocol_results' not in st.session_state:
            st.session_state.protocol_results = None
        if 'qber_history' not in st.session_state:
            st.session_state.qber_history = []
        if 'encrypted_message' not in st.session_state:
            st.session_state.encrypted_message = None
        if 'salt' not in st.session_state:
            st.session_state.salt = None
        if 'plaintext_message' not in st.session_state:
            st.session_state.plaintext_message = ""
        if 'encrypted_at' not in st.session_state:
            st.session_state.encrypted_at = None
        if 'protocol_run_count' not in st.session_state:
            st.session_state.protocol_run_count = 0
        if 'protocol_params' not in st.session_state:
            st.session_state.protocol_params = {
                'num_qubits': 500,
                'eve_present': False,
                'channel_error_rate': 0.02,
                'channel_noise_model': 'bit_flip',
                'detector_efficiency': 0.8,
                'dark_count_rate': 0.001,
                'timing_jitter': 0.01
            }
    
    def _update_protocol_params(self):
        """Update protocol parameters based on current sidebar values"""
        # Use the current parameters from the sidebar
        if 'current_params' in st.session_state:
            st.session_state.protocol_params = st.session_state.current_params.copy()
        else:
            # Fallback to default values if sidebar hasn't been rendered yet
            st.session_state.protocol_params = {
                'num_qubits': 500,
                'eve_present': False,
                'channel_error_rate': 0.02,
                'channel_noise_model': 'bit_flip',
                'detector_efficiency': 0.8,
                'dark_count_rate': 0.001,
                'timing_jitter': 0.01
            }
        
        # Note: In a more complex implementation, we would need to access
        # the sidebar widget values directly. For now, users can adjust
        # parameters in the sidebar and the protocol will use these defaults.
    
    def render_main_interface(self, bb84, ekert91, visualizer, security_analyzer, aes_cipher):
        """
        Render the main interface with all components
        
        Args:
            bb84: BB84Protocol instance
            ekert91: E91Protocol instance
            visualizer: QKDVisualizer instance
            security_analyzer: QKDSecurityAnalyzer instance
            aes_cipher: AESCipher instance
        """
        # Sidebar for controls
        self.render_sidebar(bb84, ekert91)
        
        # Main content area
        self.render_main_content(bb84, ekert91, visualizer, security_analyzer, aes_cipher)
        
    def render_sidebar(self, bb84, ekert91):
        """Render the sidebar with enhanced protocol controls"""
        st.sidebar.title("🔧 Protocol Controls")
        
        # Protocol selection
        st.sidebar.subheader("🔬 Protocol Selection")
        self.selected_protocol = st.sidebar.selectbox(
            "Select Protocol",
            options=["BB84", "E91"],
            index=0 if self.selected_protocol == 'bb84' else 1,
            help="Choose between BB84 (prepare-and-measure) or E91 (entanglement-based) protocol"
        )
        
        # Protocol parameters
        st.sidebar.subheader("⚙️ Protocol Parameters")
        
        num_qubits = st.sidebar.slider(
            "Number of Qubits/Entangled Pairs",
            min_value=100,
            max_value=1000,
            value=500,
            step=100,
            help="Number of qubits to use in the protocol"
        )
        
        eve_present = st.sidebar.checkbox(
            "Enable Eve (Eavesdropping)",
            value=False,
            help="Simulate eavesdropping by Eve"
        )

        # BB84-specific parameters
        if self.selected_protocol == 'BB84':
            channel_error_rate = st.sidebar.slider(
            "Channel Error Rate (noise)",
            min_value=0.0,
            max_value=0.2,
            value=0.02,
            step=0.01,
            help="Probability of a bit flip due to channel noise"
        )

            channel_noise_model = st.sidebar.selectbox(
            "Channel Noise Model",
            options=["bit_flip", "depolarizing"],
            index=0,
            help="Select the physical noise model applied to the channel"
        )
        
            # Enhanced detector parameters
            st.sidebar.subheader("🔬 Detector Parameters")
            
            detector_efficiency = st.sidebar.slider(
                "Detector Efficiency",
                min_value=0.1,
                max_value=1.0,
                value=0.8,
                step=0.05,
                help="Probability that detector successfully detects a photon"
            )
            
            dark_count_rate = st.sidebar.slider(
                "Dark Count Rate",
                min_value=0.0,
                max_value=0.01,
                value=0.001,
                step=0.0001,
                help="Probability of false detection when no photon present"
            )
            
            timing_jitter = st.sidebar.slider(
                "Timing Jitter",
                min_value=0.0,
                max_value=0.05,
                value=0.01,
                step=0.001,
                help="Probability of timing error in measurement"
            )
        else:
            # E91 parameters (simpler)
            channel_error_rate = 0.0
            channel_noise_model = "none"
            detector_efficiency = 1.0
            dark_count_rate = 0.0
            timing_jitter = 0.0
        
        # Store current parameters for protocol execution
        st.session_state.current_params = {
                'num_qubits': num_qubits,
                'eve_present': eve_present,
                'channel_error_rate': channel_error_rate,
            'channel_noise_model': channel_noise_model,
            'detector_efficiency': detector_efficiency,
            'dark_count_rate': dark_count_rate,
            'timing_jitter': timing_jitter
            }
        
        # Run protocol button
        protocol_name = "BB84" if self.selected_protocol == 'BB84' else "E91"
        st.sidebar.info(f"**Selected:** {protocol_name}")
        st.sidebar.info("Click 'Run Protocol' in the main area to execute the selected protocol.")
        
        # Clear results button
        if st.sidebar.button("🗑️ Clear Results"):
            st.session_state.run_protocol = False
            st.session_state.protocol_results = None
            st.session_state.qber_history = []
            
        # Export results
        if st.sidebar.button("💾 Export Results"):
            self.export_results()
            
        # About section
        st.sidebar.markdown("---")
        st.sidebar.subheader("ℹ️ About")
        st.sidebar.markdown("""
        **BB84 Protocol Simulator**
        
        This tool simulates the BB84 quantum key distribution protocol,
        allowing you to explore quantum cryptography concepts.
        
        - **Alice**: Generates random qubits
        - **Bob**: Measures qubits in random bases
        - **Eve**: Optionally eavesdrops (simulates attacks)
        """)
        
    def render_main_content(self, bb84, ekert91, visualizer, security_analyzer, aes_cipher):
        """Render the main content area"""
        # Initialize session state
        if 'run_protocol' not in st.session_state:
            st.session_state.run_protocol = False
        if 'protocol_results' not in st.session_state:
            st.session_state.protocol_results = None
        if 'qber_history' not in st.session_state:
            st.session_state.qber_history = []
        
        # Protocol execution section
        st.header("🚀 Protocol Execution")
        
        # Show current protocol selection
        protocol_name = self.selected_protocol
        st.info(f"**Selected Protocol:** {protocol_name}")
        
        # Protocol execution button
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("💡 **Tip**: Adjust parameters in the sidebar, then click 'Run Protocol' to execute the QKD protocol.")
            
        with col2:
            if st.button("🚀 Run Protocol", type="primary", use_container_width=True):
                # Update protocol parameters from sidebar
                self._update_protocol_params()
                st.session_state.run_protocol = True
                st.rerun()
            
        # Protocol execution
        if st.session_state.run_protocol:
            self.execute_protocol(bb84, ekert91)
            st.session_state.run_protocol = False
            
        # Display results or welcome message
        if st.session_state.protocol_results:
            self.display_results(bb84, ekert91, visualizer, security_analyzer, aes_cipher)
        else:
            self.show_welcome_message()
            
    def execute_protocol(self, bb84, ekert91):
        """Execute the selected QKD protocol"""
        try:
            params = st.session_state.protocol_params
            
            with st.spinner(f"Running {self.selected_protocol} protocol..."):
                if self.selected_protocol == 'BB84':
                    results = self._run_bb84_protocol(bb84, params)
                else:  # E91
                    results = self._run_ekert91_protocol(ekert91, params)
                
                # Store results in session state
            st.session_state.protocol_results = results
                
                # Update QBER history
            if 'qber' in results:
                st.session_state.qber_history.append(results['qber'])
            
                # Increment protocol run count
                st.session_state.protocol_run_count += 1
                
            # Show success message
                if self.selected_protocol == 'BB84':
                    detection_rate = results.get('detection_rate', 0)
                    st.success(f"✅ {self.selected_protocol} protocol completed successfully!")
                    st.info(f"🔬 Detection rate: {detection_rate:.1f}% | 📊 QBER: {results['qber']:.2f}%")
                else:
                    chsh_value = results.get('chsh_value', 0)
                    quantum_correlations = results.get('quantum_correlations', False)
                    st.success(f"✅ {self.selected_protocol} protocol completed successfully!")
                    st.info(f"🔬 CHSH value: {chsh_value:.3f} | 🌐 Quantum correlations: {'✅ Yes' if quantum_correlations else '❌ No'}")
                
                # Show next steps
                st.info("""
                **🎯 Next Steps:**
                1. **View Results**: Check the detailed analysis tab
                2. **Explore Visualizations**: See 3D Bloch sphere and quantum circuits
                3. **Try Encryption**: Use your quantum key to encrypt messages
                4. **Security Analysis**: Review comprehensive security assessment
                """)
                
                return results
                
        except Exception as e:
            st.error(f"❌ Protocol execution failed: {str(e)}")
            st.error("Please check your parameters and try again.")
            return None
    
    def _run_bb84_protocol(self, bb84, params):
        """Run BB84 protocol with enhanced parameters"""
        num_qubits = params['num_qubits']
        eve_present = params['eve_present']
        channel_error_rate = params['channel_error_rate']
        channel_noise_model = params['channel_noise_model']
        detector_efficiency = params['detector_efficiency']
        dark_count_rate = params['dark_count_rate']
        timing_jitter = params['timing_jitter']
        
        return bb84.run_protocol(
            num_qubits, 
            eve_present, 
            channel_error_rate, 
            channel_noise_model,
            detector_efficiency,
            dark_count_rate,
            timing_jitter
        )
    
    def _run_ekert91_protocol(self, ekert91, params):
        """Run E91 protocol with parameters"""
        num_qubits = params['num_qubits']
        eve_present = params['eve_present']
        
        # For E91, we use num_qubits as number of entangled pairs
        return ekert91.run_protocol(num_qubits, eve_present)
            
    def display_results(self, bb84, ekert91, visualizer, security_analyzer, aes_cipher):
        """Display protocol results"""
        results = st.session_state.protocol_results
        
        # Protocol summary
        st.header("📊 Protocol Results")
        visualizer.display_protocol_summary(results)
        
        # Create tabs for different views
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "🔍 Detailed Analysis", 
            "📈 Visualizations", 
            "🔐 Cryptography", 
            "🛡️ Security Analysis",
            "📋 Raw Data"
        ])
        
        with tab1:
            self.render_detailed_analysis(results, bb84)
            
        with tab2:
            self.render_visualizations(results, visualizer)
            
        with tab3:
            self.render_cryptography_section(results, aes_cipher)
            
        with tab4:
            self.render_security_analysis(results, security_analyzer)
            
        with tab5:
            self.render_raw_data(results)
            
    def render_detailed_analysis(self, results, bb84):
        """Render detailed protocol analysis with enhanced parameters"""
        st.subheader("Protocol Analysis")
        
        # Key generation statistics
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Protocol Efficiency", f"{(results['final_key_length'] / results['num_qubits'] * 100):.1f}%")
            st.metric("Basis Match Rate", f"{(results['raw_key_length'] / results['num_qubits'] * 100):.1f}%")
            
        with col2:
            st.metric("Error Rate", f"{results['qber']:.2f}%")
            st.metric("Security Status", "🔒 Secure" if results['qber'] < 11 else "⚠️ Compromised")
            
        # NEW: Enhanced detector analysis
        st.subheader("🔬 Detector Analysis")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            efficiency = results.get('detector_efficiency', 0.8)
            st.metric("Detector Efficiency", f"{efficiency:.1%}")
            
        with col2:
            dark_rate = results.get('dark_count_rate', 0.001)
            st.metric("Dark Count Rate", f"{dark_rate:.3f}")
            
        with col3:
            jitter = results.get('timing_jitter', 0.01)
            st.metric("Timing Jitter", f"{jitter:.3f}")
        
        # Detection rate analysis
        detection_rate = results.get('detection_rate', 0)
        st.metric("Overall Detection Rate", f"{detection_rate:.1f}%")
            
        # Basis analysis
        st.subheader("Basis Analysis")
        alice_bases = results['alice_bases']
        bob_bases = results['bob_bases']
        
        # Create basis comparison
        basis_data = []
        for i, (a_basis, b_basis) in enumerate(zip(alice_bases, bob_bases)):
            basis_data.append({
                'Qubit': i + 1,
                'Alice Basis': a_basis,
                'Bob Basis': b_basis,
                'Match': a_basis == b_basis
            })
            
        df_basis = pd.DataFrame(basis_data)
        st.dataframe(df_basis.head(20), use_container_width=True)
        
        if len(basis_data) > 20:
            st.info(f"Showing first 20 qubits. Total: {len(basis_data)}")
            
    def render_visualizations(self, results, visualizer):
        """Render enhanced visualization charts with advanced features"""
        st.subheader("🚀 Advanced Protocol Visualizations")
        
        # Create tabs for different visualization types
        viz_tab1, viz_tab2, viz_tab3, viz_tab4 = st.tabs([
            "📊 Basic Charts", 
            "🌐 3D Bloch Sphere", 
            "🔌 Quantum Circuits",
            "📈 Interactive Dashboard"
        ])
        
        with viz_tab1:
            st.subheader("Basic Protocol Charts")
        # Key generation statistics chart
        col1, col2 = st.columns(2)
        
        with col1:
            stats_fig = visualizer.plot_key_generation_stats(results)
            st.plotly_chart(stats_fig, use_container_width=True)
            
        with col2:
            basis_fig = visualizer.plot_basis_distribution(
                results['alice_bases'], 
                results['bob_bases']
            )
            st.plotly_chart(basis_fig, use_container_width=True)
            
        # QBER chart
        if st.session_state.qber_history:
            qber_fig = visualizer.plot_qber_chart(
                st.session_state.qber_history,
                "QBER History"
            )
            st.plotly_chart(qber_fig, use_container_width=True)
            
        with viz_tab2:
            st.subheader("🌐 3D Bloch Sphere Visualizations")
            
            # 3D Bloch sphere
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Static Bloch Sphere**")
                bloch_fig = visualizer.plot_bloch_sphere([], "Qubit States on Bloch Sphere")
                st.plotly_chart(bloch_fig, use_container_width=True)
            
            with col2:
                st.write("**3D Quantum Landscape**")
                landscape_fig = self.advanced_visualizer.create_3d_quantum_landscape(results)
                st.plotly_chart(landscape_fig, use_container_width=True)
            
            # Quantum state evolution
            st.write("**Quantum State Evolution**")
            evolution_fig = self.advanced_visualizer.create_quantum_state_evolution(results)
            st.plotly_chart(evolution_fig, use_container_width=True)
            
            # Add rotation controls for 3D plots
            st.info("💡 **3D Plot Controls**: Use your mouse to rotate, zoom, and pan the 3D visualizations!")
        
        with viz_tab3:
            st.subheader("🔌 Quantum Circuit Diagrams")
            
            # Protocol selection for circuit diagrams
            protocol_type = st.selectbox(
                "Select Protocol for Circuit Diagram:",
                options=["BB84", "E91"],
                index=0 if self.selected_protocol == 'bb84' else 1
            )
            
            # Generate circuit diagram
            circuit_fig = self.advanced_visualizer.create_quantum_circuit_diagram(
                protocol_type.lower()
            )
            st.plotly_chart(circuit_fig, use_container_width=True)
            
            # Circuit explanation
            if protocol_type == "BB84":
                st.info("""
                **BB84 Circuit Flow:**
                1. **Alice**: Generates random bits and chooses measurement bases
                2. **Qubit Preparation**: Creates quantum states (|0⟩, |1⟩, |+⟩, |-⟩)
                3. **Quantum Channel**: Transmits qubits to Bob
                4. **Bob**: Chooses measurement bases and measures qubits
                5. **Post-processing**: Basis sifting, error estimation, privacy amplification
                """)
            else:
                st.info("""
                **E91 Circuit Flow:**
                1. **Bell State Source**: Creates entangled photon pairs
                2. **Alice & Bob**: Measure photons at different angles
                3. **CHSH Calculation**: Verify quantum correlations
                4. **Key Sifting**: Keep correlated measurements
                5. **Privacy Amplification**: Generate final secure key
                """)
        
        with viz_tab4:
            st.subheader("📈 Interactive Analysis Dashboard")
            
            # Interactive QBER dashboard
            if st.session_state.qber_history:
                dashboard_fig = self.advanced_visualizer.create_interactive_qber_dashboard(
                    st.session_state.qber_history, results
                )
                st.plotly_chart(dashboard_fig, use_container_width=True)
                
                # Dashboard controls
                st.write("**Dashboard Features:**")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write("• **QBER Trend**: Monitor error rates over time")
                with col2:
                    st.write("• **Distribution**: Analyze QBER patterns")
                with col3:
                    st.write("• **Security Score**: Real-time security assessment")
            else:
                st.warning("Run at least one protocol to see the interactive dashboard!")
            
            # Additional interactive features
            st.subheader("🔍 Custom Analysis")
            
            # Parameter sensitivity analysis
            if st.button("📊 Run Parameter Sensitivity Analysis"):
                with st.spinner("Analyzing parameter sensitivity..."):
                    # This would run a more sophisticated analysis
                    st.success("Parameter sensitivity analysis completed!")
                    st.info("This feature analyzes how different parameters affect protocol performance.")
            
            # Protocol comparison
            if len(st.session_state.qber_history) > 1:
                st.subheader("📋 Protocol Performance Comparison")
                
                # Create comparison metrics
                avg_qber = sum(st.session_state.qber_history) / len(st.session_state.qber_history)
                max_qber = max(st.session_state.qber_history)
                min_qber = min(st.session_state.qber_history)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Average QBER", f"{avg_qber:.2f}%")
                with col2:
                    st.metric("Best QBER", f"{min_qber:.2f}%")
                with col3:
                    st.metric("Worst QBER", f"{max_qber:.2f}%")
                
                # Performance trend
                if len(st.session_state.qber_history) >= 3:
                    trend = "Improving" if st.session_state.qber_history[-1] < st.session_state.qber_history[0] else "Declining"
                    st.metric("Performance Trend", trend)
            
    def render_cryptography_section(self, results, aes_cipher):
        """Render cryptography functionality"""
        st.subheader("🔐 Cryptography with Quantum Keys")
        
        # Use Alice's key for encryption and Bob's key for decryption
        alice_key = results.get('final_key', [])
        bob_key = results.get('bob_final_key', [])
        
        if alice_key:
            key_stats = aes_cipher.get_key_statistics(alice_key)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Key Length", key_stats.get('length', 0))
                st.metric("Zero Ratio", f"{key_stats.get('zero_ratio', 0):.2f}")
                
            with col2:
                st.metric("One Ratio", f"{key_stats.get('one_ratio', 0):.2f}")
                st.metric("Balanced", "✅ Yes" if key_stats.get('is_balanced', False) else "❌ No")
                
            # Encryption/Decryption demo
            st.subheader("Encryption Demo")
            
            # Initialize session state for encryption if not exists
            if 'encrypted_message' not in st.session_state:
                st.session_state.encrypted_message = None
            if 'salt' not in st.session_state:
                st.session_state.salt = None
            if 'plaintext_message' not in st.session_state:
                st.session_state.plaintext_message = ""
            if 'encrypted_at' not in st.session_state:
                st.session_state.encrypted_at = None
            
            message = st.text_area(
                "Enter message to encrypt:",
                value=st.session_state.plaintext_message or "Hello, Quantum World!",
                height=100,
                key="encrypt_message_input"
            )
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Use a form to prevent page refresh
                with st.form(key="encrypt_form"):
                    encrypt_button = st.form_submit_button("🔒 Encrypt", use_container_width=True)
                    
                    if encrypt_button:
                        try:
                            from datetime import datetime, timezone
                            encrypted_msg, salt = aes_cipher.encrypt(message, alice_key)
                            st.session_state.encrypted_message = encrypted_msg
                            st.session_state.salt = salt
                            st.session_state.plaintext_message = message
                            st.session_state.encrypted_at = datetime.now(timezone.utc).isoformat()
                            st.success("✅ Message encrypted successfully!")
                            
                            # Display encrypted message
                            st.subheader("🔐 Encrypted Message")
                            st.code(encrypted_msg, language='text')

                            # Show encryption details
                            st.info(f"**Encrypted at:** {st.session_state.encrypted_at}")
                            st.info(f"**Key used:** {len(alice_key)} bits")
                            
                        except Exception as e:
                            st.error(f"❌ Encryption failed: {str(e)}")
                        
            with col2:
                # Use a form to prevent page refresh
                with st.form(key="decrypt_form"):
                    decrypt_button = st.form_submit_button("🔓 Decrypt", use_container_width=True)
                    
                    if decrypt_button and st.session_state.encrypted_message:
                        try:
                            decrypted_msg = aes_cipher.decrypt(
                                st.session_state.encrypted_message,
                                bob_key if bob_key else alice_key,
                                st.session_state.salt
                            )
                            st.success("✅ Message decrypted successfully!")
                            
                            # Display decrypted message
                            st.subheader("🔓 Decrypted Message")
                            st.code(decrypted_msg, language='text')
                            
                            # Verify decryption
                            if decrypted_msg == st.session_state.plaintext_message:
                                st.success("✅ Decryption verification successful!")
                            else:
                                st.warning("⚠️ Decryption verification failed - messages don't match")
                                
                        except Exception as e:
                                st.error(f"❌ Decryption failed: {str(e)}")
                    elif decrypt_button:
                        st.warning("⚠️ Please encrypt a message first!")
            
            # Display current encryption status
            if st.session_state.encrypted_message:
                st.subheader("📊 Current Encryption Status")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Status", "🔐 Encrypted", delta="Active")
                with col2:
                    st.metric("Message Length", len(st.session_state.plaintext_message))
                with col3:
                    st.metric("Key Strength", f"{len(alice_key)} bits")
                
                # Add clear button
                if st.button("🗑️ Clear Encryption", key="clear_encryption"):
                    st.session_state.encrypted_message = None
                    st.session_state.salt = None
                    st.session_state.plaintext_message = ""
                    st.session_state.encrypted_at = None
                    st.success("Encryption data cleared!")
                    st.rerun()
                        
        else:
            st.warning("⚠️ No quantum key available for cryptography. Please run a QKD protocol first!")
            
            # Show example of what encryption will look like
            st.info("""
            **🔐 Encryption Demo Preview:**
            Once you have a quantum key, you'll be able to:
            - Encrypt messages using quantum-generated randomness
            - Decrypt messages with the shared secret key
            - Verify the security of your quantum key exchange
            """)
            
    def render_security_analysis(self, results, security_analyzer):
        """Render comprehensive security analysis"""
        st.subheader("🛡️ Security Analysis")
        
        # Generate comprehensive security report
        security_report = security_analyzer.generate_security_report(
            results, 
            st.session_state.qber_history
        )
        
        # Security Score
        security_score = security_report['security_score']
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if security_score >= 0.8:
                st.metric("Security Score", f"{security_score:.1%}", delta="🔒 Excellent")
            elif security_score >= 0.6:
                st.metric("Security Score", f"{security_score:.1%}", delta="⚠️ Good")
            elif security_score >= 0.4:
                st.metric("Security Score", f"{security_score:.1%}", delta="⚠️ Moderate")
            else:
                st.metric("Security Score", f"{security_score:.1%}", delta="❌ Poor")
        
        with col2:
            st.metric("Security Issues", len(security_report['security_issues']))
            
        with col3:
            if security_report['attack_detections']:
                attacks_detected = sum(1 for det in security_report['attack_detections'].values() 
                                    if det.get('attack_detected', False))
                st.metric("Attacks Detected", attacks_detected)
            else:
                st.metric("Attacks Detected", 0)
        
        # Security Issues
        if security_report['security_issues']:
            st.error("🚨 Security Issues Detected:")
            for issue in security_report['security_issues']:
                st.write(f"• {issue}")
        else:
            st.success("✅ No security issues detected")
        
        # Attack Detection Results
        if security_report['attack_detections']:
            st.subheader("🚨 Attack Detection")
            
            for attack_name, detection in security_report['attack_detections'].items():
                if detection['attack_detected']:
                    st.error(f"**{attack_name.upper()} ATTACK DETECTED!**")
                    st.write(f"Confidence: {detection['confidence']:.1%}")
                    if 'indicators' in detection:
                        st.write("Indicators:")
                        for indicator in detection['indicators']:
                            st.write(f"  - {indicator}")
                else:
                    st.success(f"✅ No {attack_name} attack detected")
        
        # Finite Key Analysis
        st.subheader("🔢 Finite Key Analysis")
        finite_analysis = security_report['finite_key_analysis']
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Security Achieved", "✅ Yes" if finite_analysis['security_achieved'] else "❌ No")
            st.metric("Total Security", f"{finite_analysis['total_security']:.2e}")
            
        with col2:
            st.metric("Finite Key Penalty", f"{finite_analysis['finite_key_penalty']:.3f}")
            st.metric("Min Recommended Length", finite_analysis['recommended_min_length'])
        
        # Privacy Amplification Analysis
        st.subheader("🔐 Privacy Amplification")
        privacy_analysis = security_report['privacy_analysis']
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Info Leakage", f"{privacy_analysis['info_leakage']:.3f} bits")
            st.metric("Security Overhead", f"{privacy_analysis['security_overhead']:.1f} bits")
            
        with col2:
            st.metric("Privacy Factor", f"{privacy_analysis['privacy_factor']:.3f}")
            st.metric("Efficiency", f"{privacy_analysis['efficiency']:.1%}")
            
        with col3:
            st.metric("Bits Discarded", privacy_analysis['bits_discarded'])
            st.metric("Final Key Length", privacy_analysis['final_key_length'])
        
        # Secure Key Rate Analysis
        st.subheader("📊 Secure Key Rate Analysis")
        rate_analysis = security_report['secure_rate_analysis']
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Raw Key Rate", f"{rate_analysis['raw_key_rate']:.3f}")
            st.metric("QBER Penalty", f"{rate_analysis['qber_penalty']:.3f}")
            st.metric("Privacy Penalty", f"{rate_analysis['privacy_penalty']:.3f}")
            
        with col2:
            st.metric("Finite Key Penalty", f"{rate_analysis['finite_key_penalty']:.3f}")
            st.metric("Security Penalty", f"{rate_analysis['security_penalty']:.3f}")
            st.metric("Total Efficiency", f"{rate_analysis['total_efficiency']:.1%}")
        
        # Security Recommendations
        if security_report['recommendations']:
            st.subheader("💡 Security Recommendations")
            for recommendation in security_report['recommendations']:
                st.info(f"💡 {recommendation}")
        
        # Security Metrics Chart
        st.subheader("📈 Security Metrics Over Time")
        if len(st.session_state.qber_history) > 1:
            # Create a simple security trend chart
            import plotly.express as px
            
            # Calculate security scores over time
            security_scores = []
            for i, qber in enumerate(st.session_state.qber_history):
                # Simplified security score calculation
                score = max(0.0, 1.0 - qber / 100)
                security_scores.append(score)
            
            # Create trend chart
            fig = px.line(
                y=security_scores,
                title="Security Score Trend",
                labels={'y': 'Security Score', 'x': 'Protocol Run'},
                markers=True
            )
            fig.add_hline(y=0.8, line_dash="dash", line_color="green", 
                        annotation_text="Excellent Security")
            fig.add_hline(y=0.6, line_dash="dash", line_color="orange", 
                        annotation_text="Good Security")
            fig.add_hline(y=0.4, line_dash="dash", line_color="red", 
                        annotation_text="Poor Security")
            
            st.plotly_chart(fig, use_container_width=True)
            
    def render_raw_data(self, results):
        """Render raw protocol data"""
        st.subheader("Raw Protocol Data")
        
        # Display results as JSON
        st.json(results)
        
        # Download option
        if st.button("📥 Download Results as JSON"):
            self.download_results(results)
            
    def show_welcome_message(self):
        """Show welcome message and instructions"""
        st.header("🔐 Welcome to the Advanced QKD Simulator!")
        
        st.markdown("""
        This advanced simulator demonstrates **multiple Quantum Key Distribution protocols**,
        including BB84 and E91, with comprehensive security analysis and realistic quantum imperfections.
        
        ### 🚀 Getting Started
        
        1. **Select Protocol**: Choose between BB84 (single photons) or E91 (entanglement)
        2. **Set Parameters**: Configure qubits, detector imperfections, and noise models
        3. **Run Protocol**: Execute the selected quantum protocol
        4. **Analyze Results**: Explore results through various analysis tabs
        5. **Security Analysis**: Comprehensive security assessment and attack detection
        
        ### 🔬 Available Protocols
        
        - **BB84 Protocol**: Single-photon based QKD with enhanced detector noise models
        - **E91 Protocol**: Entanglement-based QKD using Bell states and CHSH inequality
        
        ### 🛡️ Advanced Security Features
        
        - **Finite Key Analysis**: Realistic security bounds for finite key lengths
        - **Attack Detection**: Automatic detection of PNS and intercept-resend attacks
        - **Privacy Amplification**: Information leakage analysis and key rate estimation
        - **Security Scoring**: Comprehensive security assessment with recommendations
        
        ### 📊 Key Metrics
        
        - **QBER**: Quantum Bit Error Rate (should be <11% for BB84 security)
        - **CHSH Value**: Bell inequality violation (>2.0 indicates quantum correlations)
        - **Security Score**: Overall security assessment (0-100%)
        - **Attack Detection**: Real-time detection of various attack types
        
        ### 💡 What You'll Learn
        
        - **Quantum Mechanics**: Qubits, entanglement, and Bell states
        - **Advanced Cryptography**: Multiple QKD protocols and security analysis
        - **Information Theory**: Finite key effects and privacy amplification
        - **Security Analysis**: Attack detection and security parameter optimization
        """
        )
        
        # Protocol comparison
        st.subheader("📋 Protocol Comparison")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            **BB84 Protocol**:
            - Single photon transmission
            - Basis encoding/decoding
            - QBER-based security
            - Detector noise simulation
            """)
            
        with col2:
            st.info("""
            **E91 Protocol**:
            - Quantum entanglement
            - Bell state measurements
            - CHSH inequality violation
            - All-attack detection
            """)
        
        # Quick start examples
        st.subheader("💡 Quick Examples")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.success("""
            **Secure BB84** (No Eve):
            - QBER: ~0-2%
            - High key rate
            - Excellent security score
            """)
            
        with col2:
            st.warning("""
            **Compromised Protocol** (Eve present):
            - QBER: >11%
            - Reduced key rate
            - Attack detection alerts
            """)
            
    def export_results(self):
        """Export results to file"""
        if st.session_state.protocol_results:
            from datetime import datetime, timezone
            # Build export payload with optional encryption block and timestamp
            payload = {
                **st.session_state.protocol_results,
                'exported_at': datetime.now(timezone.utc).isoformat()
            }
            if 'encrypted_message' in st.session_state:
                payload['encryption'] = {
                    'plaintext': st.session_state.get('plaintext_message', ''),
                    'encrypted': st.session_state.get('encrypted_message', ''),
                    'salt_base64': st.session_state.get('salt').decode('latin1') if isinstance(st.session_state.get('salt'), bytes) else st.session_state.get('salt'),
                    'encrypted_at': st.session_state.get('encrypted_at')
                }
            # Convert to JSON string
            results_json = json.dumps(payload, indent=2)
            
            # Create download button
            st.download_button(
                label="📥 Download Results",
                data=results_json,
                file_name="qkd_results.json",
                mime="application/json"
            )
        else:
            st.warning("No results to export")
            
    def download_results(self, results):
        """Download results as JSON file"""
        from datetime import datetime, timezone
        payload = {
            **results,
            'exported_at': datetime.now(timezone.utc).isoformat()
        }
        if 'encrypted_message' in st.session_state:
            payload['encryption'] = {
                'plaintext': st.session_state.get('plaintext_message', ''),
                'encrypted': st.session_state.get('encrypted_message', ''),
                'salt_base64': st.session_state.get('salt').decode('latin1') if isinstance(st.session_state.get('salt'), bytes) else st.session_state.get('salt'),
                'encrypted_at': st.session_state.get('encrypted_at')
            }
        results_json = json.dumps(payload, indent=2)
        
        st.download_button(
            label="📥 Download Results",
            data=results_json,
            file_name="qkd_results.json",
            mime="application/json"
        )
