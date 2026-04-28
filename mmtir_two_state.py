from __future__ import annotations

import math
import random


class MMTIR_TwoState:
    """Modelo MMTIR de dos estados (L=0, H=1) en tiempo continuo/discreto."""

    def __init__(
        self,
        q0: float = 0.20,
        k_P: float = 3.0,
        k_I: float = 2.5,
        kappa_H=None,
        kappa_L=None,
    ) -> None:
        self.q0 = float(q0)
        self.k_P = float(k_P)
        self.k_I = float(k_I)

        if self.q0 <= 0:
            raise ValueError("q0 debe ser positivo.")

        if kappa_H is None:
            kappa_H = [0.65, 0.60]
        if kappa_L is None:
            kappa_L = [-0.75, -0.70]

        self.kappa_vals = {
            "H": [float(x) for x in kappa_H],
            "L": [float(x) for x in kappa_L],
        }

    def rates(self, P: float, I: float = 0.0) -> tuple[float, float]:
        """Retorna tasas continuas (q_LH, q_HL)."""
        q_LH = self.q0 * math.exp(-self.k_P * P + self.k_I * I)
        q_HL = self.q0 * math.exp(+self.k_P * P)
        return float(q_LH), float(q_HL)

    def trans_matrix(self, P: float, I: float = 0.0, dt: float = 1.0) -> list[list[float]]:
        """Matriz de transición discreta para un paso dt."""
        if dt <= 0:
            raise ValueError("dt debe ser positivo.")

        q_LH, q_HL = self.rates(P, I)
        p_LH = 1.0 - math.exp(-q_LH * dt)  # P(L→H en dt semanas)
        p_HL = 1.0 - math.exp(-q_HL * dt)
        return [[1.0 - p_LH, p_LH], [p_HL, 1.0 - p_HL]]

    def stationary(self, P: float, I: float = 0.0) -> list[float]:
        """Distribución estacionaria [π_L, π_H]."""
        q_LH, q_HL = self.rates(P, I)
        total = q_LH + q_HL
        return [q_HL / total, q_LH / total]

    def simulate(
        self,
        P_seq,
        I_seq=None,
        init: int = 0,
        dt: float = 1.0,
        seed: int | None = 42,
    ) -> list[int]:
        """Simula estados usando la cadena de Markov no homogénea."""
        P_seq = [float(x) for x in P_seq]
        if I_seq is None:
            I_seq = [0.0] * len(P_seq)
        else:
            I_seq = [float(x) for x in I_seq]

        if len(P_seq) != len(I_seq):
            raise ValueError("P_seq e I_seq deben tener la misma longitud.")
        if len(P_seq) == 0:
            return []
        if init not in (0, 1):
            raise ValueError("init debe ser 0 (L) o 1 (H).")

        rng = random.Random(seed)
        states = [0] * len(P_seq)
        states[0] = init

        for t in range(1, len(P_seq)):
            tm = self.trans_matrix(P_seq[t - 1], I_seq[t - 1], dt)
            u = rng.random()
            p_to_h = tm[states[t - 1]][1]
            states[t] = 1 if u < p_to_h else 0
        return states
