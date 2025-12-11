"""
Advanced Visualization Module for QKD Simulator

This module provides enhanced 3D visualizations, animations, and interactive charts
for quantum key distribution protocols, including Bloch sphere animations and
quantum circuit diagrams.
"""

import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import List, Dict, Tuple, Optional
import math


class AdvancedQKDVisualizer:
    """
    Advanced visualization tools for QKD protocols
    """
    
    def __init__(self):
        self.fig_size = (10, 8)
        self.colors = ['red', 'blue', 'green', 'orange', 'purple', 'cyan', 'magenta']
        
    def create_animated_bloch_sphere(self, protocol_steps: List[Dict], 
                                   title: str = "Protocol Evolution") -> go.Figure:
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
        
        # Update layout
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
            height=600
        )
        
        return fig
    
    def create_quantum_state_evolution(self, protocol_results: Dict) -> go.Figure:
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
    
    def create_interactive_qber_dashboard(self, qber_history: List[float], 
                                        protocol_results: Dict) -> go.Figure:
        """
        Create an interactive QBER analysis dashboard
        
        Args:
            qber_history: History of QBER values
            protocol_results: Current protocol results
            
        Returns:
            Plotly figure with interactive QBER analysis
        """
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
    
    def create_quantum_circuit_diagram(self, protocol_type: str = 'bb84') -> go.Figure:
        """
        Create a quantum circuit diagram representation
        
        Args:
            protocol_type: Type of protocol ('bb84' or 'e91')
            
        Returns:
            Plotly figure showing quantum circuit
        """
        if protocol_type.lower() == 'bb84':
            return self._create_bb84_circuit()
        else:
            return self._create_e91_circuit()
    
    def _create_bb84_circuit(self) -> go.Figure:
        """Create BB84 quantum circuit diagram"""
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
    
    def _create_e91_circuit(self) -> go.Figure:
        """Create E91 quantum circuit diagram"""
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
    
    def create_3d_quantum_landscape(self, protocol_results: Dict) -> go.Figure:
        """
        Create a 3D quantum landscape visualization
        
        Args:
            protocol_results: Results from QKD protocol execution
            
        Returns:
            Plotly figure showing 3D quantum landscape
        """
        fig = go.Figure()
        
        # Create 3D surface data
        x = np.linspace(-2, 2, 50)
        y = np.linspace(-2, 2, 50)
        X, Y = np.meshgrid(x, y)
        
        # Create quantum landscape (example: probability distribution)
        Z = np.exp(-(X**2 + Y**2) / 2) * np.cos(2 * np.pi * X) * np.cos(2 * np.pi * Y)
        
        # Add 3D surface
        fig.add_trace(go.Surface(
            x=X, y=Y, z=Z,
            colorscale='Viridis',
            opacity=0.8,
            name='Quantum Landscape'
        ))
        
        # Add protocol results as points
        qber = protocol_results.get('qber', 0)
        key_rate = protocol_results.get('key_rate', 0)
        raw_key_length = protocol_results.get('raw_key_length', 0)
        
        # Normalize values for 3D space
        norm_qber = (qber / 100) * 2 - 1  # Map 0-100% to -1 to 1
        norm_key_rate = key_rate * 2 - 1   # Map 0-1 to -1 to 1
        norm_length = min(1.0, raw_key_length / 1000) * 2 - 1  # Map 0-1000 to -1 to 1
        
        fig.add_trace(go.Scatter3d(
            x=[norm_qber],
            y=[norm_key_rate],
            z=[norm_length],
            mode='markers',
            marker=dict(size=10, color='red', symbol='diamond'),
            name='Protocol Result',
            text=[f'QBER: {qber:.1f}%<br>Key Rate: {key_rate:.3f}<br>Raw Key: {raw_key_length}'],
            hovertemplate='%{text}<extra></extra>'
        ))
        
        # Update layout
        fig.update_layout(
            title="3D Quantum Landscape Visualization",
            scene=dict(
                xaxis_title='QBER (Normalized)',
                yaxis_title='Key Rate (Normalized)',
                zaxis_title='Key Length (Normalized)',
                aspectmode='cube'
            ),
            width=800,
            height=600
        )
        
        return fig
