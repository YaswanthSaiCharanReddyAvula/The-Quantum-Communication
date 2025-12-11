# Quantum Key Distribution (QKD) Simulator

A comprehensive simulation tool for understanding and experimenting with quantum key distribution protocols, particularly the BB84 protocol, along with classical cryptography integration.

## 🚀 Features

- **BB84 Protocol Simulation**: Complete implementation of the BB84 quantum key distribution protocol
- **Quantum State Visualization**: Bloch sphere representations and quantum state animations
- **Eavesdropping Detection**: QBER (Quantum Bit Error Rate) analysis and Eve's interference simulation
- **Classical Cryptography**: AES-GCM encryption/decryption using generated quantum keys
- **Interactive UI**: Streamlit-based web interface for easy experimentation
- **Real-time Analysis**: Live QBER charts and security analysis

## 📁 Project Structure

```
qkd-simulator/
│── app.py                     # Main Streamlit app (entry point)
│── requirements.txt           # Python dependencies
│── README.md                  # Project description + how to run
│
├── qkd/                       # Quantum Key Distribution logic
│   ├── __init__.py
│   ├── bb84.py                # BB84 protocol simulation (Alice, Bob, Eve, QBER)
│   └── visualization.py       # Bloch sphere, QBER charts
│
├── crypto/                    # Classical cryptography (AES-GCM)
│   ├── __init__.py
│   └── aes.py                 # Encrypt/decrypt functions
│
├── ui/                        # UI components for Streamlit
│   ├── __init__.py
│   └── layout.py              # Page layout, buttons, user inputs
│
├── data/                      # Optional (save keys, logs, results)
│   └── sample_run.json
│
└── assets/                    # Diagrams, images (for slides/UI)
    └── architecture.png
```

## 🛠️ Installation

1. **Clone or download** this repository to your local machine
2. **Navigate** to the project directory:
   ```bash
   cd qkd_simulator
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 How to Run

1. **Start the Streamlit app**:
   ```bash
   streamlit run app.py
   ```
2. **Open your browser** and navigate to the displayed URL (usually `http://localhost:8501`)
3. **Start experimenting** with QKD protocols!

## 🔬 Usage

### Basic QKD Simulation
1. Set the number of qubits for key generation
2. Choose measurement bases for Alice and Bob
3. Optionally enable Eve's eavesdropping
4. Run the simulation and observe results

### Security Analysis
- Monitor QBER (Quantum Bit Error Rate)
- Analyze key generation rates
- Detect potential eavesdropping attempts
- Compare secure vs. compromised key generation

### Classical Cryptography
- Use generated quantum keys for AES-GCM encryption
- Encrypt and decrypt sample messages
- Verify key security and randomness

## 📊 What You'll Learn

- **Quantum Mechanics**: Understanding qubits, superposition, and measurement
- **Cryptography**: Key distribution, encryption, and security principles
- **Information Theory**: Error rates, key generation, and security analysis
- **Practical Applications**: Real-world QKD implementation considerations

## 🔧 Customization

- Modify protocol parameters in `qkd/bb84.py`
- Add new visualization methods in `qkd/visualization.py`
- Extend cryptographic functions in `crypto/aes.py`
- Customize UI layout in `ui/layout.py`

## 📚 Educational Resources

This simulator is designed for:
- **Students** learning quantum cryptography
- **Researchers** exploring QKD protocols
- **Professionals** understanding quantum security
- **Enthusiasts** interested in quantum computing

## 🤝 Contributing

Feel free to:
- Report bugs and issues
- Suggest new features
- Improve documentation
- Add new protocols or visualizations

## 📄 License

This project is open source and available under the MIT License.

## 🆘 Support

If you encounter any issues or have questions:
1. Check the error messages in the terminal
2. Verify all dependencies are installed correctly
3. Ensure you're using Python 3.8+ and compatible package versions

---

**Happy Quantum Computing! 🚀🔐**

