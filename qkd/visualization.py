"""
QKD Visualization Module

This module provides visualization tools for quantum key distribution,
including Bloch sphere representations and QBER charts.
"""

import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Tuple
import streamlit as st


class QKDVisualizer:
    """
    Visualization tools for QKD protocols
    """
    
    def __init__(self):
        self.fig_size = (10, 8)
        
    def plot_bloch_sphere(self, qubit_states: List, title: str = "Qubit States on Bloch Sphere"):
        """
        Create a Bloch sphere visualization of qubit states
        
        Args:
            qubit_states: List of qubit states to visualize
            title: Plot title
        """
        fig = go.Figure()
        
        # Create Bloch sphere surface
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        x = np.outer(np.cos(u), np.sin(v))
        y = np.outer(np.sin(u), np.sin(v))
        z = np.outer(np.ones(np.size(u)), np.cos(v))
        
        # Add sphere surface
        fig.add_trace(go.Surface(
            x=x, y=y, z=z,
            opacity=0.3,
            colorscale='Blues',
            showscale=False,
            name='Bloch Sphere'
        ))
        
        # Add qubit states
        colors = ['red', 'blue', 'green', 'orange', 'purple']
        for i, qubit in enumerate(qubit_states[:5]):  # Limit to first 5 for clarity
            if hasattr(qubit, 'state_vector'):
                # Convert state vector to Bloch sphere coordinates
                coords = self._state_to_bloch_coords(qubit.state_vector)
                fig.add_trace(go.Scatter3d(
                    x=[coords[0]], y=[coords[1]], z=[coords[2]],
                    mode='markers',
                    marker=dict(size=8, color=colors[i % len(colors)]),
                    name=f'Qubit {i+1} ({qubit.basis}{qubit.value})'
                ))
        
        # Add basis vectors
        basis_vectors = {
            '|0⟩': [0, 0, 1],
            '|1⟩': [0, 0, -1],
            '|+⟩': [1, 0, 0],
            '|-⟩': [-1, 0, 0]
        }
        
        for name, coords in basis_vectors.items():
            fig.add_trace(go.Scatter3d(
                x=[coords[0]], y=[coords[1]], z=[coords[2]],
                mode='markers+text',
                marker=dict(size=6, color='black'),
                text=[name],
                textposition='middle center',
                name=name
            ))
        
        # Update layout
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                aspectmode='cube'
            ),
            width=600,
            height=600
        )
        
        return fig
    
    def _state_to_bloch_coords(self, state_vector: np.ndarray) -> Tuple[float, float, float]:
        """
        Convert qubit state vector to Bloch sphere coordinates
        
        Args:
            state_vector: 2D complex array representing qubit state
            
        Returns:
            Tuple of (x, y, z) coordinates on Bloch sphere
        """
        # Extract real and imaginary parts
        alpha, beta = state_vector
        
        # Calculate Bloch sphere coordinates
        x = 2 * np.real(alpha * np.conj(beta))
        y = 2 * np.imag(alpha * np.conj(beta))
        z = np.abs(alpha)**2 - np.abs(beta)**2
        
        return x, y, z
    
    def plot_qber_chart(self, qber_history: List[float], title: str = "QBER Over Time"):
        """
        Create a QBER chart showing error rates over time
        
        Args:
            qber_history: List of QBER values
            title: Chart title
        """
        fig = px.line(
            y=qber_history,
            title=title,
            labels={'y': 'QBER (%)', 'x': 'Protocol Run'},
            markers=True
        )
        
        # Add threshold line
        fig.add_hline(
            y=11.0,
            line_dash="dash",
            line_color="red",
            annotation_text="BB84 Threshold (11%)",
            annotation_position="top right"
        )
        
        fig.update_layout(
            width=600,
            height=400,
            showlegend=False
        )
        
        return fig
    
    def plot_key_generation_stats(self, stats: Dict):
        """
        Create a bar chart showing key generation statistics
        
        Args:
            stats: Dictionary containing key generation statistics
        """
        labels = ['Raw Key Length', 'Final Key Length']
        values = [stats.get('raw_key_length', 0), stats.get('final_key_length', 0)]
        
        fig = px.bar(
            x=labels,
            y=values,
            title="Key Generation Results",
            labels={'y': 'Number of Bits', 'x': 'Key Type'},
            color=values,
            color_continuous_scale='Blues'
        )
        
        fig.update_layout(
            width=500,
            height=400,
            showlegend=False
        )
        
        return fig
    
    def plot_basis_distribution(self, alice_bases: List[str], bob_bases: List[str]):
        """
        Create a comparison chart of Alice and Bob's basis choices
        
        Args:
            alice_bases: List of Alice's basis choices
            bob_bases: List of Bob's basis choices
        """
        # Count basis choices
        alice_z = alice_bases.count('Z')
        alice_x = alice_bases.count('X')
        bob_z = bob_bases.count('Z')
        bob_x = bob_bases.count('X')
        
        fig = go.Figure(data=[
            go.Bar(name='Alice', x=['Z Basis', 'X Basis'], y=[alice_z, alice_x]),
            go.Bar(name='Bob', x=['Z Basis', 'X Basis'], y=[bob_z, bob_x])
        ])
        
        fig.update_layout(
            title="Basis Choice Distribution",
            barmode='group',
            width=500,
            height=400
        )
        
        return fig
    
    def display_protocol_summary(self, results: Dict):
        """
        Display a summary of protocol results using Streamlit
        
        Args:
            results: Dictionary containing protocol results
        """
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Qubits Used", results.get('num_qubits', 0))
            
        with col2:
            st.metric("Raw Key Length", results.get('raw_key_length', 0))
            
        with col3:
            st.metric("Final Key Length", results.get('final_key_length', 0))
            
        with col4:
            qber = results.get('qber', 0)
            st.metric("QBER", f"{qber:.2f}%")
            
        # Security indicator
        if results.get('eve_present', False):
            st.error("⚠️ Eve detected! Protocol compromised.")
        else:
            st.success("✅ No eavesdropping detected. Protocol secure.")
            
        # Key rate indicator
        key_rate = results.get('key_rate', 0)
        if key_rate > 0.3:
            st.success(f"🔑 Good key rate: {key_rate:.1%}")
        elif key_rate > 0.1:
            st.warning(f"⚠️ Moderate key rate: {key_rate:.1%}")
        else:
            st.error(f"❌ Poor key rate: {key_rate:.1%}")
    
    def create_animation_frame(self, step: int, protocol_data: Dict):
        """
        Create an animation frame for protocol visualization
        
        Args:
            step: Current step number
            protocol_data: Protocol data for the step
            
        Returns:
            Plotly figure for the animation frame
        """
        # This is a placeholder for animation functionality
        # In a full implementation, this would create animated transitions
        return self.plot_bloch_sphere([], f"Protocol Step {step}")

    def plot_bloch_sphere_animation(self, protocol_steps: List[Dict], title: str = "Protocol Evolution") -> go.Figure:
        """
        Create an animated Bloch sphere showing protocol evolution
        
        Args:
            protocol_steps: List of protocol states at different steps
            title: Animation title
            
        Returns:
            Plotly figure with animation frames
        """
        fig = go.Figure()
        
        # Create Bloch sphere surface
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        x = np.outer(np.cos(u), np.sin(v))
        y = np.outer(np.sin(u), np.sin(v))
        z = np.outer(np.ones(np.size(u)), np.cos(v))
        
        # Add sphere surface
        fig.add_trace(go.Surface(
            x=x, y=y, z=z,
            opacity=0.2,
            colorscale='Blues',
            showscale=False,
            name='Bloch Sphere',
            hoverinfo='skip'
        ))
        
        # Add basis vectors with labels
        basis_vectors = {
            '|0⟩': [0, 0, 1],
            '|1⟩': [0, 0, -1],
            '|+⟩': [1, 0, 0],
            '|-⟩': [-1, 0, 0],
            '|i⟩': [0, 1, 0],
            '|-i⟩': [0, -1, 0]
        }
        
        for name, coords in basis_vectors.items():
            fig.add_trace(go.Scatter3d(
                x=[coords[0]], y=[coords[1]], z=[coords[2]],
                mode='markers+text',
                marker=dict(size=8, color='black', symbol='diamond'),
                text=[name],
                textposition='middle center',
                name=name,
                showlegend=False
            ))
        
        # Add coordinate axes
        axis_length = 1.5
        fig.add_trace(go.Scatter3d(
            x=[0, axis_length], y=[0, 0], z=[0, 0],
            mode='lines',
            line=dict(color='red', width=3),
            name='X-axis',
            showlegend=False
        ))
        fig.add_trace(go.Scatter3d(
            x=[0, 0], y=[0, axis_length], z=[0, 0],
            mode='lines',
            line=dict(color='green', width=3),
            name='Y-axis',
            showlegend=False
        ))
        fig.add_trace(go.Scatter3d(
            x=[0, 0], y=[0, 0], z=[0, axis_length],
            mode='lines',
            line=dict(color='blue', width=3),
            name='Z-axis',
            showlegend=False
        ))
        
        # Add animation frames for protocol evolution
        if protocol_steps:
            frames = []
            for i, step in enumerate(protocol_steps):
                frame_data = []
                
                # Add sphere surface
                frame_data.append(go.Surface(
                    x=x, y=y, z=z,
                    opacity=0.2,
                    colorscale='Blues',
                    showscale=False
                ))
                
                # Add basis vectors
                for name, coords in basis_vectors.items():
                    frame_data.append(go.Scatter3d(
                        x=[coords[0]], y=[coords[1]], z=[coords[2]],
                        mode='markers+text',
                        marker=dict(size=8, color='black', symbol='diamond'),
                        text=[name],
                        textposition='middle center'
                    ))
                
                # Add coordinate axes
                frame_data.append(go.Scatter3d(
                    x=[0, axis_length], y=[0, 0], z=[0, 0],
                    mode='lines',
                    line=dict(color='red', width=3)
                ))
                frame_data.append(go.Scatter3d(
                    x=[0, 0], y=[0, axis_length], z=[0, 0],
                    mode='lines',
                    line=dict(color='green', width=3)
                ))
                frame_data.append(go.Scatter3d(
                    x=[0, 0], y=[0, 0], z=[0, axis_length],
                    mode='lines',
                    line=dict(color='blue', width=3)
                ))
                
                # Add qubit states for this step
                if 'qubit_states' in step:
                    colors = ['red', 'blue', 'green', 'orange', 'purple']
                    for j, qubit in enumerate(step['qubit_states'][:5]):
                        if hasattr(qubit, 'state_vector'):
                            coords = self._state_to_bloch_coords(qubit.state_vector)
                            frame_data.append(go.Scatter3d(
                                x=[coords[0]], y=[coords[1]], z=[coords[2]],
                                mode='markers',
                                marker=dict(size=10, color=colors[j % len(colors)]),
                                name=f'Qubit {j+1}'
                            ))
                
                frames.append(go.Frame(data=frame_data, name=f'Step {i+1}'))
            
            fig.frames = frames
        
        # Update layout with animation controls
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                aspectmode='cube',
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            width=700,
            height=600,
            updatemenus=[{
                'type': 'buttons',
                'showactive': False,
                'buttons': [
                    {
                        'label': 'Play',
                        'method': 'animate',
                        'args': [None, {
                            'frame': {'duration': 500, 'redraw': True},
                            'fromcurrent': True,
                            'transition': {'duration': 300}
                        }]
                    },
                    {
                        'label': 'Pause',
                        'method': 'animate',
                        'args': [[None], {
                            'frame': {'duration': 0, 'redraw': False},
                            'mode': 'immediate',
                            'transition': {'duration': 0}
                        }]
                    }
                ]
            }],
            sliders=[{
                'steps': [
                    {
                        'args': [[f'Step {i+1}'], {
                            'frame': {'duration': 300, 'redraw': True},
                            'mode': 'immediate',
                            'transition': {'duration': 300}
                        }],
                        'label': f'Step {i+1}',
                        'method': 'animate'
                    } for i in range(len(protocol_steps))
                ],
                'active': 0,
                'currentvalue': {'prefix': 'Step: '},
                'len': 0.9,
                'x': 0.1,
                'xanchor': 'left',
                'y': 0,
                'yanchor': 'top'
            }]
        )
        
        return fig

    def plot_quantum_state_evolution(self, protocol_results: Dict) -> go.Figure:
        """
        Create a 3D visualization showing quantum state evolution during the protocol
        
        Args:
            protocol_results: Results from QKD protocol execution
            
        Returns:
            Plotly figure showing state evolution
        """
        fig = go.Figure()
        
        # Extract protocol data
        alice_bases = protocol_results.get('alice_bases', [])
        bob_bases = protocol_results.get('bob_bases', [])
        alice_bits = protocol_results.get('alice_bits', [])
        bob_bits = protocol_results.get('bob_bits', [])
        
        if not alice_bases or not bob_bases:
            return fig
        
        # Create evolution timeline
        timeline = np.linspace(0, 1, len(alice_bases))
        
        # Plot Alice's states
        alice_states = []
        for i, (basis, bit) in enumerate(zip(alice_bases, alice_bits)):
            if basis == 'Z':
                if bit == 0:
                    state = [0, 0, 1]  # |0⟩
                else:
                    state = [0, 0, -1]  # |1⟩
            else:  # X basis
                if bit == 0:
                    state = [1, 0, 0]  # |+⟩
                else:
                    state = [-1, 0, 0]  # |-⟩
            alice_states.append(state)
        
        # Plot Bob's measurements
        bob_states = []
        for i, (basis, bit) in enumerate(zip(bob_bases, bob_bits)):
            if basis == 'Z':
                if bit == 0:
                    state = [0, 0, 1]  # |0⟩
                else:
                    state = [0, 0, -1]  # |1⟩
            else:  # X basis
                if bit == 0:
                    state = [1, 0, 0]  # |+⟩
                else:
                    state = [-1, 0, 0]  # |-⟩
            bob_states.append(state)
        
        # Convert to numpy arrays
        alice_states = np.array(alice_states)
        bob_states = np.array(bob_states)
        
        # Add Alice's state evolution
        fig.add_trace(go.Scatter3d(
            x=alice_states[:, 0],
            y=alice_states[:, 1],
            z=alice_states[:, 2],
            mode='lines+markers',
            name='Alice States',
            line=dict(color='red', width=3),
            marker=dict(size=4, color='red'),
            hovertemplate='<b>Alice</b><br>Step: %{customdata}<br>X: %{x:.2f}<br>Y: %{y:.2f}<br>Z: %{z:.2f}<extra></extra>',
            customdata=list(range(len(alice_states)))
        ))
        
        # Add Bob's state evolution
        fig.add_trace(go.Scatter3d(
            x=bob_states[:, 0],
            y=bob_states[:, 1],
            z=bob_states[:, 2],
            mode='lines+markers',
            name='Bob States',
            line=dict(color='blue', width=3),
            marker=dict(size=4, color='blue'),
            hovertemplate='<b>Bob</b><br>Step: %{customdata}<br>X: %{x:.2f}<br>Y: %{y:.2f}<br>Z: %{z:.2f}<extra></extra>',
            customdata=list(range(len(bob_states)))
        ))
        
        # Add Bloch sphere surface
        u = np.linspace(0, 2 * np.pi, 20)
        v = np.linspace(0, np.pi, 20)
        x = np.outer(np.cos(u), np.sin(v))
        y = np.outer(np.sin(u), np.sin(v))
        z = np.outer(np.ones(np.size(u)), np.cos(v))
        
        fig.add_trace(go.Surface(
            x=x, y=y, z=z,
            opacity=0.1,
            colorscale='Blues',
            showscale=False,
            name='Bloch Sphere',
            hoverinfo='skip'
        ))
        
        # Add basis vectors
        basis_vectors = {
            '|0⟩': [0, 0, 1],
            '|1⟩': [0, 0, -1],
            '|+⟩': [1, 0, 0],
            '|-⟩': [-1, 0, 0]
        }
        
        for name, coords in basis_vectors.items():
            fig.add_trace(go.Scatter3d(
                x=[coords[0]], y=[coords[1]], z=[coords[2]],
                mode='markers+text',
                marker=dict(size=6, color='black'),
                text=[name],
                textposition='middle center',
                name=name,
                showlegend=False
            ))
        
        # Update layout
        fig.update_layout(
            title="Quantum State Evolution During Protocol",
            scene=dict(
                xaxis_title='X',
                yaxis_title='Y',
                zaxis_title='Z',
                aspectmode='cube',
                camera=dict(
                    eye=dict(x=1.5, y=1.5, z=1.5)
                )
            ),
            width=800,
            height=600,
            showlegend=True
        )
        
        return fig

    def plot_interactive_qber_analysis(self, qber_history: List[float], 
                                     protocol_results: Dict) -> go.Figure:
        """
        Create an interactive QBER analysis with multiple views
        
        Args:
            qber_history: History of QBER values
            protocol_results: Current protocol results
            
        Returns:
            Plotly figure with interactive QBER analysis
        """
        from plotly.subplots import make_subplots
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('QBER Trend', 'QBER Distribution', 'Security Analysis', 'Protocol Performance'),
            specs=[[{"type": "scatter"}, {"type": "histogram"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        # QBER Trend
        if len(qber_history) > 1:
            fig.add_trace(
                go.Scatter(
                    y=qber_history,
                    mode='lines+markers',
                    name='QBER Trend',
                    line=dict(color='red', width=3),
                    marker=dict(size=6)
                ),
                row=1, col=1
            )
            
            # Add security threshold
            fig.add_hline(
                y=11.0,
                line_dash="dash",
                line_color="red",
                annotation_text="BB84 Threshold (11%)",
                row=1, col=1
            )
        
        # QBER Distribution
        if qber_history:
            fig.add_trace(
                go.Histogram(
                    x=qber_history,
                    nbinsx=20,
                    name='QBER Distribution',
                    marker_color='lightblue',
                    opacity=0.7
                ),
                row=1, col=2
            )
            
            # Add threshold line
            fig.add_vline(
                x=11.0,
                line_dash="dash",
                line_color="red",
                annotation_text="11% Threshold",
                row=1, col=2
            )
        
        # Security Analysis
        qber = protocol_results.get('qber', 0)
        security_score = max(0, 100 - qber * 5)  # Simple security score
        
        fig.add_trace(
            go.Bar(
                x=['Security Score'],
                y=[security_score],
                name='Security Score',
                marker_color='green' if security_score > 80 else 'orange' if security_score > 60 else 'red'
            ),
            row=2, col=1
        )
        
        # Protocol Performance
        raw_key_length = protocol_results.get('raw_key_length', 0)
        final_key_length = protocol_results.get('final_key_length', 0)
        efficiency = (final_key_length / raw_key_length * 100) if raw_key_length > 0 else 0
        
        fig.add_trace(
            go.Scatter(
                x=['Raw Key', 'Final Key'],
                y=[raw_key_length, final_key_length],
                mode='markers+text',
                name='Key Lengths',
                marker=dict(size=15, color=['blue', 'green']),
                text=[f'{raw_key_length}', f'{final_key_length}'],
                textposition='top center'
            ),
            row=2, col=2
        )
        
        # Update layout
        fig.update_layout(
            title="Interactive QBER Analysis Dashboard",
            height=800,
            showlegend=False
        )
        
        # Update axes labels
        fig.update_xaxes(title_text="Protocol Run", row=1, col=1)
        fig.update_yaxes(title_text="QBER (%)", row=1, col=1)
        fig.update_xaxes(title_text="QBER (%)", row=1, col=2)
        fig.update_yaxes(title_text="Frequency", row=1, col=2)
        fig.update_yaxes(title_text="Security Score (%)", row=2, col=1)
        fig.update_yaxes(title_text="Key Length (bits)", row=2, col=2)
        
        return fig

    def plot_quantum_circuit_diagram(self, protocol_type: str = 'bb84') -> go.Figure:
        """
        Create a quantum circuit diagram representation
        
        Args:
            protocol_type: Type of protocol ('bb84' or 'e91')
            
        Returns:
            Plotly figure showing quantum circuit
        """
        if protocol_type.lower() == 'bb84':
            return self._plot_bb84_circuit()
        else:
            return self._plot_e91_circuit()
    
    def _plot_bb84_circuit(self) -> go.Figure:
        """Plot BB84 quantum circuit diagram"""
        fig = go.Figure()
        
        # Circuit elements
        elements = [
            # Alice's side
            {'name': 'Random Bit', 'x': 0, 'y': 0, 'type': 'box'},
            {'name': 'Basis Choice', 'x': 0, 'y': 1, 'type': 'box'},
            {'name': 'Qubit Prep', 'x': 0, 'y': 2, 'type': 'box'},
            {'name': 'H Gate', 'x': 0, 'y': 3, 'type': 'gate'},
            
            # Channel
            {'name': 'Quantum Channel', 'x': 1, 'y': 1.5, 'type': 'channel'},
            
            # Bob's side
            {'name': 'Basis Choice', 'x': 2, 'y': 1, 'type': 'box'},
            {'name': 'Measurement', 'x': 2, 'y': 2, 'type': 'box'},
            {'name': 'H Gate', 'x': 2, 'y': 3, 'type': 'gate'},
            
            # Classical post-processing
            {'name': 'Basis Sifting', 'x': 1.5, 'y': 4, 'type': 'box'},
            {'name': 'Error Estimation', 'x': 1.5, 'y': 5, 'type': 'box'},
            {'name': 'Privacy Amplification', 'x': 1.5, 'y': 6, 'type': 'box'}
        ]
        
        # Add elements
        for element in elements:
            if element['type'] == 'box':
                fig.add_shape(
                    type="rect",
                    x0=element['x']-0.3, y0=element['y']-0.2,
                    x1=element['x']+0.3, y1=element['y']+0.2,
                    line=dict(color="black", width=2),
                    fillcolor="lightblue"
                )
                fig.add_annotation(
                    x=element['x'], y=element['y'],
                    text=element['name'],
                    showarrow=False,
                    font=dict(size=10)
                )
            elif element['type'] == 'gate':
                fig.add_shape(
                    type="rect",
                    x0=element['x']-0.2, y0=element['y']-0.15,
                    x1=element['x']+0.2, y1=element['y']+0.15,
                    line=dict(color="red", width=2),
                    fillcolor="lightcoral"
                )
                fig.add_annotation(
                    x=element['x'], y=element['y'],
                    text=element['name'],
                    showarrow=False,
                    font=dict(size=8)
                )
            elif element['type'] == 'channel':
                fig.add_shape(
                    type="line",
                    x0=element['x']-0.4, y0=element['y'],
                    x1=element['x']+0.4, y1=element['y'],
                    line=dict(color="green", width=3, dash="dash")
                )
                fig.add_annotation(
                    x=element['x'], y=element['y']+0.3,
                    text=element['name'],
                    showarrow=False,
                    font=dict(size=10)
                )
        
        # Add arrows for flow
        arrows = [
            {'start': [0, 0.5], 'end': [0, 1.5]},
            {'start': [0, 1.5], 'end': [0, 2.5]},
            {'start': [0, 2.5], 'end': [0, 3.5]},
            {'start': [0, 3.5], 'end': [1, 1.5]},
            {'start': [1, 1.5], 'end': [2, 1.5]},
            {'start': [2, 1.5], 'end': [2, 2.5]},
            {'start': [2, 2.5], 'end': [2, 3.5]},
            {'start': [0, 3.5], 'end': [1.5, 4.5]},
            {'start': [1.5, 4.5], 'end': [1.5, 5.5]},
            {'start': [1.5, 5.5], 'end': [1.5, 6.5]}
        ]
        
        for arrow in arrows:
            fig.add_annotation(
                x=arrow['end'][0], y=arrow['end'][1],
                ax=arrow['start'][0], ay=arrow['start'][1],
                arrowhead=2,
                arrowsize=1,
                arrowwidth=2,
                arrowcolor="black"
            )
        
        # Update layout
        fig.update_layout(
            title="BB84 Quantum Circuit Diagram",
            xaxis=dict(showgrid=False, showticklabels=False, range=[-0.5, 2.5]),
            yaxis=dict(showgrid=False, showticklabels=False, range=[-0.5, 7]),
            width=800,
            height=600,
            showlegend=False
        )
        
        return fig
    
    def _plot_e91_circuit(self) -> go.Figure:
        """Plot E91 quantum circuit diagram"""
        fig = go.Figure()
        
        # Circuit elements for E91
        elements = [
            # Entanglement source
            {'name': 'Bell State\nSource', 'x': 0, 'y': 0, 'type': 'box'},
            
            # Alice's measurements
            {'name': 'Alice\nMeasurement', 'x': -1, 'y': 1, 'type': 'box'},
            {'name': 'Angle α', 'x': -1, 'y': 2, 'type': 'gate'},
            
            # Bob's measurements
            {'name': 'Bob\nMeasurement', 'x': 1, 'y': 1, 'type': 'box'},
            {'name': 'Angle β', 'x': 1, 'y': 2, 'type': 'gate'},
            
            # Classical post-processing
            {'name': 'CHSH\nCalculation', 'x': 0, 'y': 3, 'type': 'box'},
            {'name': 'Key Sifting', 'x': 0, 'y': 4, 'type': 'box'},
            {'name': 'Privacy\nAmplification', 'x': 0, 'y': 5, 'type': 'box'}
        ]
        
        # Add elements
        for element in elements:
            if element['type'] == 'box':
                fig.add_shape(
                    type="rect",
                    x0=element['x']-0.4, y0=element['y']-0.3,
                    x1=element['x']+0.4, y1=element['y']+0.3,
                    line=dict(color="black", width=2),
                    fillcolor="lightgreen"
                )
                fig.add_annotation(
                    x=element['x'], y=element['y'],
                    text=element['name'],
                    showarrow=False,
                    font=dict(size=10)
                )
            elif element['type'] == 'gate':
                fig.add_shape(
                    type="rect",
                    x0=element['x']-0.3, y0=element['y']-0.2,
                    x1=element['x']+0.3, y1=element['y']+0.2,
                    line=dict(color="purple", width=2),
                    fillcolor="lavender"
                )
                fig.add_annotation(
                    x=element['x'], y=element['y'],
                    text=element['name'],
                    showarrow=False,
                    font=dict(size=10)
                )
        
        # Add entanglement lines
        fig.add_shape(
            type="line",
            x0=0, y0=0.3,
            x1=-1, y1=0.7,
            line=dict(color="red", width=3)
        )
        fig.add_shape(
            type="line",
            x0=0, y0=0.3,
            x1=1, y1=0.7,
            line=dict(color="red", width=3)
        )
        
        # Add arrows for flow
        arrows = [
            {'start': [-1, 1.3], 'end': [-1, 1.7]},
            {'start': [1, 1.3], 'end': [1, 1.7]},
            {'start': [-1, 1.7], 'end': [0, 2.7]},
            {'start': [1, 1.7], 'end': [0, 2.7]},
            {'start': [0, 2.7], 'end': [0, 3.7]},
            {'start': [0, 3.7], 'end': [0, 4.7]},
            {'start': [0, 4.7], 'end': [0, 5.7]}
        ]
        
        for arrow in arrows:
            fig.add_annotation(
                x=arrow['end'][0], y=arrow['end'][1],
                ax=arrow['start'][0], ay=arrow['start'][1],
                arrowhead=2,
                arrowsize=1,
                arrowwidth=2,
                arrowcolor="black"
            )
        
        # Update layout
        fig.update_layout(
            title="E91 Quantum Circuit Diagram",
            xaxis=dict(showgrid=False, showticklabels=False, range=[-1.5, 1.5]),
            yaxis=dict(showgrid=False, showticklabels=False, range=[-0.5, 6]),
            width=800,
            height=600,
            showlegend=False
        )
        
        return fig
