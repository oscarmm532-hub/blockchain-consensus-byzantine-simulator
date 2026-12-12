# Proof-of-Stake (PoS) & Byzantine Fault Tolerance (BFT) Consensus Simulator

A distributed systems and cryptoeconomic simulation engine built with **Python**, **NumPy**, **Pandas**, and **Matplotlib** that models **Proof-of-Stake (PoS)** validator committees, **Byzantine Fault Tolerance ($\ge 2/3$ supermajority finality)**, network latency partitions, and **equivocation slashing economics**.

## Distributed Consensus & Cryptoeconomic Architecture
```mermaid
flowchart LR
    A["Pareto-Weighted Validator Set<br/>Honest vs. Byzantine Stake"] --> B["Epoch & Network Partition Engine<br/>Latency Spikes & Attestation Drop"]
    B --> C["BFT Supermajority Evaluator<br/>2/3 Stake Finality Threshold"]
    B --> D["Equivocation & Slashing Module<br/>Double-Vote Penalties vs. Yield"]
    C --> E["Protocol Resilience Report<br/>Finality Latency & Slashing Curves"]
    D --> E
```

## BFT Finality & Slashing Simulation Report
<img width="530" height="208" alt="image" src="https://github.com/user-attachments/assets/75fde069-a28b-4cf2-b80b-22824c9cee44" />

## Project Structure
* `src/consensus_bft_simulator.py` — Simulates 180 consensus epochs across 120 Pareto-weighted validators, injects asynchronous network partitions, evaluates BFT finality under safe (`22%`) versus threshold-breaching (`34%`) Byzantine stake shares, tracks cumulative slashing penalties against honest staking rewards, and exports `consensus_bft_report.png`.
* `requirements.txt` — Project dependencies.

## Key Technical Highlights
* **BFT Supermajority Threshold Verification:** Demonstrates empirically how finality remains resilient below the theoretical $f < 1/3$ Byzantine fault bound even during network partitions, whereas exceeding $33.3\%$ malicious stake halts deterministic block finalization.
* **Cryptoeconomic Slashing Incentives:** Quantifies how immediate protocol slashing of equivocating validators erodes malicious voting power over time while preserving honest attestation rewards.
* **Asynchronous Network Partition Stress Testing:** Models latency-induced attestation timeouts to measure epoch finality delays under degraded peer-to-peer propagation.

## How to Run Locally
```bash
git clone [https://github.com/oscarmm532-hub/blockchain-consensus-byzantine-simulator.git](https://github.com/oscarmm532-hub/blockchain-consensus-byzantine-simulator.git)
cd blockchain-consensus-byzantine-simulator
pip install -r requirements.txt
python src/consensus_bft_simulator.py
```

