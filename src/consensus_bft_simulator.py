import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def simulate_pos_bft_epochs(
    n_validators: int = 120,
    byzantine_stake_share: float = 0.22,
    n_epochs: int = 180,
    base_network_latency_ms: float = 140.0,
    seed: int = 42,
):
  """Simula épocas de consenso PoS-BFT, finalidad (>2/3 stake), particiones y slashing."""
  rng = np.random.default_rng(seed)

  # Distribución realista tipo Pareto de stake (32 ETH mínimo por validador)
  raw_stakes = 32.0 * (1.0 + rng.pareto(a=2.1, size=n_validators))
  total_stake = float(np.sum(raw_stakes))

  # Asignar validadores bizantinos hasta cubrir exactamente byzantine_stake_share
  perm = rng.permutation(n_validators)
  is_byzantine = np.zeros(n_validators, dtype=bool)
  acc_stake = 0.0
  for idx in perm:
    if acc_stake / total_stake < byzantine_stake_share:
      is_byzantine[idx] = True
      acc_stake += raw_stakes[idx]

  actual_byz_share = float(np.sum(raw_stakes[is_byzantine]) / total_stake)
  honest_stake = raw_stakes[~is_byzantine].copy()
  byz_stake = raw_stakes[is_byzantine].copy()

  records = []
  cumulative_slashed_eth = 0.0
  cumulative_honest_rewards_eth = 0.0

  for epoch in range(1, n_epochs + 1):
    # Inyectar evento de partición de red temporal entre épocas 75 y 105
    if 75 <= epoch <= 105:
      latency_ms = base_network_latency_ms * rng.uniform(2.6, 4.4)
      partition_active = True
    else:
      latency_ms = base_network_latency_ms * rng.uniform(0.8, 1.35)
      partition_active = False

    # Probabilidad de que un validador honesto atestigüe a tiempo según latencia de red
    attest_prob = float(np.clip(1.0 - max(0.0, (latency_ms - 250.0) / 900.0), 0.58, 0.995))
    honest_online_mask = rng.random(len(honest_stake)) < attest_prob
    honest_attesting_stake = float(np.sum(honest_stake[honest_online_mask]))

    # Comportamiento bizantino: intento de equivocación (double-voting) o retención de voto
    equivocation_attack = rng.random() < (0.35 if partition_active else 0.12)
    if equivocation_attack and len(byz_stake) > 0:
      # Subconjunto bizantino firma bloques conflictivos -> detección y slashing inmediato
      attackers = rng.random(len(byz_stake)) < 0.45
      slashed_this_epoch = float(np.sum(byz_stake[attackers]) * 0.08)
      byz_stake[attackers] = np.maximum(byz_stake[attackers] - slashed_this_epoch / max(np.sum(attackers), 1), 0.0)
      byz_supporting_stake = 0.0
    else:
      slashed_this_epoch = 0.0
      # En épocas normales los nodos bizantinos a veces fingen honestidad para cobrar rewards
      byz_supporting_stake = float(np.sum(byz_stake)) * (0.0 if partition_active else 0.5)

    active_total_stake = float(np.sum(honest_stake) + np.sum(byz_stake))
    supermajority_ratio = (honest_attesting_stake + byz_supporting_stake) / max(active_total_stake, 1e-6)

    # Regla de finalidad BFT: requiere >= 2/3 (66.67%) del stake activo
    finalized = supermajority_ratio >= (2.0 / 3.0)
    finality_epochs_delay = 1 if finalized else rng.integers(3, 8)

    # Recompensa base de época para validadores honestos activos
    epoch_reward = float(np.sum(honest_stake[honest_online_mask])) * 0.00018
    cumulative_honest_rewards_eth += epoch_reward
    cumulative_slashed_eth += slashed_this_epoch

    records.append({
        "epoch": epoch,
        "latency_ms": latency_ms,
        "supermajority_pct": supermajority_ratio * 100.0,
        "finalized": finalized,
        "finality_delay": finality_epochs_delay,
        "slashed_eth": slashed_this_epoch,
        "cum_slashed_eth": cumulative_slashed_eth,
        "cum_honest_rewards_eth": cumulative_honest_rewards_eth,
    })

  return pd.DataFrame(records), actual_byz_share, total_stake


def run_bft_consensus_study():
  # Simulación principal con 22% de stake bizantino (< 33.3% umbral BFT)
  df_22, byz_22, tot_stake = simulate_pos_bft_epochs(byzantine_stake_share=0.22, seed=42)
  # Escenario de estrés al límite del umbral BFT (34% de stake bizantino > 1/3)
  df_34, byz_34, _ = simulate_pos_bft_epochs(byzantine_stake_share=0.34, seed=42)

  finality_rate_22 = float(df_22["finalized"].mean() * 100.0)
  finality_rate_34 = float(df_34["finalized"].mean() * 100.0)
  total_slashed = float(df_22["cum_slashed_eth"].iloc[-1])
  total_rewards = float(df_22["cum_honest_rewards_eth"].iloc[-1])

  print("=== Proof-of-Stake (PoS) & Byzantine Fault Tolerance Consensus Report ===")
  print(f"Total Network Stake: {tot_stake:,.1f} ETH across 120 Validators")
  print(f"Scenario A (Byzantine Stake = {byz_22*100:.1f}% < 33.3% BFT Limit): Finality Rate = {finality_rate_22:.1f}%")
  print(f"Scenario B (Byzantine Stake = {byz_34*100:.1f}% > 33.3% BFT Limit): Finality Rate = {finality_rate_34:.1f}%")
  print(f"Cumulative Byzantine Stake Slashed (Scenario A): {total_slashed:,.2f} ETH")
  print(f"Cumulative Honest Attestation Rewards (Scenario A): {total_rewards:,.2f} ETH")

  fig, axes = plt.subplots(1, 2, figsize=(15.0, 6.0), dpi=150)

  # Panel 1: Evolución de Supermayoría BFT y umbral de finalidad 66.7%
  axes[0].plot(
      df_22["epoch"],
      df_22["supermajority_pct"],
      color="#2563eb",
      linewidth=2.0,
      label=f"Safe Regime ({byz_22*100:.0f}% Byzantine Stake)",
  )
  axes[0].plot(
      df_34["epoch"],
      df_34["supermajority_pct"],
      color="#dc2626",
      linewidth=1.8,
      alpha=0.85,
      label=f"BFT Threshold Breach ({byz_34*100:.0f}% Byzantine Stake)",
  )
  axes[0].axhline(
      66.67,
      color="#16a34a",
      linestyle="--",
      linewidth=1.8,
      label="BFT Supermajority Finality Threshold (66.7%)",
  )
  axes[0].axvspan(75, 105, color="#f59e0b", alpha=0.16, label="Simulated Network Latency Partition")

  axes[0].set_xlabel("Consensus Epoch")
  axes[0].set_ylabel("Attesting Stake Supermajority (%)")
  axes[0].set_title(
      "1. BFT Supermajority & Finality Under Network Partition",
      fontsize=10.8,
      fontweight="bold",
  )
  axes[0].set_ylim(42, 102)
  axes[0].grid(True, linestyle="--", alpha=0.35)
  axes[0].legend(fontsize=8.3, loc="lower left")

  # Panel 2: Economía de Slashing vs. Recompensas Honestas
  axes[1].plot(
      df_22["epoch"],
      df_22["cum_slashed_eth"],
      color="#b91c1c",
      linewidth=2.3,
      label="Cumulative Slashed Byzantine Stake (ETH)",
  )
  axes[1].plot(
      df_22["epoch"],
      df_22["cum_honest_rewards_eth"],
      color="#059669",
      linewidth=2.3,
      label="Cumulative Honest Validator Rewards (ETH)",
  )
  axes[1].axvspan(75, 105, color="#f59e0b", alpha=0.16, label="Partition Attack Window")

  axes[1].set_xlabel("Consensus Epoch")
  axes[1].set_ylabel("Cumulative Protocol Value (ETH)")
  axes[1].set_title(
      "2. Cryptoeconomic Security: Slashing Penalties vs. Staking Yield",
      fontsize=10.8,
      fontweight="bold",
  )
  axes[1].grid(True, linestyle="--", alpha=0.35)
  axes[1].legend(fontsize=8.3, loc="upper left")

  plt.tight_layout()
  plt.savefig("consensus_bft_report.png")
  print("\nBFT consensus simulation report saved as: consensus_bft_report.png")


if __name__ == "__main__":
  run_bft_consensus_study()
