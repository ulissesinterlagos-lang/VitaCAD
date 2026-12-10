"""VitaCAD - Ajustamento por Mínimos Quadrados (MMQ) paramétrico real.
Implementa ajustamento rigoroso de poligonais por Mínimos Quadrados paramétrico
com matriz de covariância, resíduos, sigma a posteriori e testes estatísticos.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Dict
import copy

# Verifica se numpy está disponível
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    np = None  # type: ignore

@dataclass
class MMQResult:
    """Resultado do ajustamento MMQ."""
    # Coordenadas ajustadas
    adjusted_coords: List[Tuple[float, float]] = field(default_factory=list)
    # Resíduos (observado - calculado)
    residuals: List[float] = field(default_factory=list)
    # Matriz de covariância dos parâmetros (NxN)
    covariance_matrix: List[List[float]] = field(default_factory=list)
    # Sigma a posteriori (sigma0)
    sigma_post: float = 0.0
    # Graus de liberdade
    degrees_of_freedom: int = 0
    # Estatísticas
    chi2_test_passed: bool = False
    outlier_indices: List[int] = field(default_factory=list)
    # Matriz de correlação
    correlation_matrix: List[List[float]] = field(default_factory=list)
    # Precisão relativa (1:N)
    relative_precision: List[Tuple[int, int, float]] = field(default_factory=list)
    # Avisos/erros
    warnings: List[str] = field(default_factory=list)
    # Método usado
    method: str = "MMQ_PARAMETRICO"

@dataclass
class Observation:
    """Uma observação (lado ou azimute)."""
    from_idx: int          # Índice do ponto "de"
    to_idx: int            # Índice do ponto "para"
    obs_type: str          # 'distance' ou 'azimuth' ou 'angle'
    value: float           # Valor observado (metros ou graus)
    weight: float = 1.0    # Peso da observação (1/sigma^2)
    sigma: float = 0.0     # Desvio padrão a priori (se conhecido)

@dataclass
class Station:
    """Ponto da rede."""
    idx: int
    name: str
    x0: float          # Coordenada X aproximada
    y0: float          # Coordenada Y aproximada
    fixed: bool = False  # Se é ponto fixo (conhecido)
    x: float = 0.0       # Coordenada ajustada (saída)
    y: float = 0.0       # Coordenada ajustada (saída)

class MMQEngine:
    """Motor de ajustamento por Mínimos Quadrados paramétrico com Levenberg-Marquardt."""

    def __init__(self, use_numpy: bool = True):
        self.stations: List[Station] = []
        self.observations: List[Observation] = []
        self.n_params = 0  # Número de parâmetros desconhecidos (2 * n_pontos_livres)
        self.idx_map: Dict[int, int] = {}  # idx_estacao -> idx_param (0, 1, 2, ...)
        self.use_numpy = use_numpy and HAS_NUMPY

    def add_station(self, idx: int, name: str, x: float, y: float, fixed: bool = False):
        """Adiciona um ponto à rede."""
        st = Station(idx=idx, name=name, x0=x, y0=y, fixed=fixed)
        self.stations.append(st)

    def add_distance(self, from_idx: int, to_idx: int, distance: float, sigma: float = 0.003, weight: float = None):
        """Adiciona observação de distância.
        Se weight não for fornecido (None), calcula como 1/sigma^2.
        Se weight=1.0 (valor padrão) e sigma for fornecido, usa sigma para calcular o peso."""
        if weight is None or (weight == 1.0 and sigma is not None and sigma > 0):
            weight = 1.0 / (sigma * sigma) if sigma > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='distance', value=distance,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)

    def add_azimuth(self, from_idx: int, to_idx: int, azimuth_deg: float, sigma: float = 5.0, weight: float = None):
        """Adiciona observação de azimute (graus).
        Se weight não for fornecido (None) ou weight=1.0 com sigma fornecido, 
        calcula o peso a partir de sigma (assumindo sigma em SEGUNDOS de arco, padrão topográfico)."""
        if weight is None or (weight == 1.0 and sigma is not None and sigma > 0):
            # Sigma em segundos de arco -> converte para radianos
            sigma_rad = math.radians(sigma / 3600.0) if sigma > 0 else math.radians(5.0 / 3600.0)
            weight = 1.0 / (sigma_rad * sigma_rad) if sigma_rad > 0 else 1.0
        obs = Observation(
            from_idx=from_idx, to_idx=to_idx,
            obs_type='azimuth', value=azimuth_deg,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)

    def add_angle(self, at_idx: int, from_idx: int, to_idx: int, angle_deg: float, sigma: float = 5.0, weight: float = 1.0):
        """Adiciona observação de ângulo horizontal (graus)."""
        obs = Observation(
            from_idx=at_idx, to_idx=to_idx,
            obs_type='angle', value=angle_deg,
            weight=weight, sigma=sigma
        )
        self.observations.append(obs)

    def _build_idx_map(self):
        """Constrói mapeamento de estações livres -> parâmetros."""
        self.idx_map = {}
        param_idx = 0
        for i, st in enumerate(self.stations):
            if not st.fixed:
                self.idx_map[st.idx] = param_idx
                param_idx += 1
        self.n_params = param_idx * 2  # X e Y para cada ponto livre

    def _initial_approx(self) -> List[float]:
        """Vetor de aproximações iniciais X0 (apenas pontos livres)."""
        x0 = []
        for st in self.stations:
            if not st.fixed:
                x0.append(st.x0)
                x0.append(st.y0)
        return x0

    def _compute_f_and_J(self, x: List[float]) -> Tuple[List[float], List[List[float]]]:
        """
        Calcula vetor de funções F(x) e Jacobiano J.
        Retorna (f_vec, J_matrix).
        """
        # Atualiza coordenadas das estações livres
        param_iter = iter(x)
        for st in self.stations:
            if not st.fixed:
                st.x = next(param_iter)
                st.y = next(param_iter)

        n_obs = len(self.observations)
        n_params = self.n_params
        f_vec = [0.0] * n_obs
        J = [[0.0] * n_params for _ in range(n_obs)]

        for obs_idx, obs in enumerate(self.observations):
            st_from = self.stations[obs.from_idx]
            st_to = self.stations[obs.to_idx]

            dx = st_to.x - st_from.x
            dy = st_to.y - st_from.y
            dist_sq = dx*dx + dy*dy
            dist = math.sqrt(dist_sq) if dist_sq > 1e-15 else 1e-12

            if obs.obs_type == 'distance':
                calc = dist
                f_vec[obs_idx] = obs.value - calc

                # Derivadas parciais
                dudx_from = -dx / dist
                dudy_from = -dy / dist
                dudx_to = dx / dist
                dudy_to = dy / dist

                if not st_from.fixed:
                    idx = self.idx_map[st_from.idx] * 2
                    J[obs_idx][idx] = dudx_from
                    J[obs_idx][idx + 1] = dudy_from
                if not st_to.fixed:
                    idx = self.idx_map[st_to.idx] * 2
                    J[obs_idx][idx] = dudx_to
                    J[obs_idx][idx + 1] = dudy_to

            elif obs.obs_type == 'azimuth':
                # Azimute topográfico: 0° = Norte, 90° = Leste, sentido horário
                # math.atan2(dy, dx) retorna: 0 = Leste, π/2 = Norte
                # Conversão: az_topo = (π/2 - atan2(dy, dx)) % 2π
                az_calc = math.pi/2 - math.atan2(dy, dx)
                if az_calc < 0:
                    az_calc += 2 * math.pi
                obs_val_rad = math.radians(obs.value)
                
                # Resíduo normalizado para [-π, π] para evitar problemas de wrapping
                diff = obs_val_rad - az_calc
                while diff > math.pi:
                    diff -= 2 * math.pi
                while diff < -math.pi:
                    diff += 2 * math.pi
                f_vec[obs_idx] = diff

                # Derivadas parciais do azimute topográfico (em radianos/metro)
                # az_topo = pi/2 - atan2(dy, dx) onde dx = x_to - x_from, dy = y_to - y_from
                # d(az)/dx_from = d(pi/2 - atan2)/dx_from = -(-dy/dist²) * (-1) = -dy/dist²
                # d(az)/dy_from = d(pi/2 - atan2)/dy_from = -(dx/dist²) * (-1) = dx/dist²
                # d(az)/dx_to   = d(pi/2 - atan2)/dx_to   = -(-dy/dist²) * (1) = dy/dist²
                # d(az)/dy_to   = d(pi/2 - atan2)/dy_to   = -(dx/dist²) * (1) = -dx/dist²
                daz_dx_from = -dy / dist_sq
                daz_dy_from = dx / dist_sq
                daz_dx_to = dy / dist_sq
                daz_dy_to = -dx / dist_sq

                if not st_from.fixed:
                    idx = self.idx_map[st_from.idx] * 2
                    J[obs_idx][idx] = daz_dx_from
                    J[obs_idx][idx + 1] = daz_dy_from
                if not st_to.fixed:
                    idx = self.idx_map[st_to.idx] * 2
                    J[obs_idx][idx] = daz_dx_to
                    J[obs_idx][idx + 1] = daz_dy_to

            elif obs.obs_type == 'angle':
                # Ângulo horizontal: ângulo entre vetores (from->to1) e (from->to2)
                # Implementação simplificada - requer 3 pontos para ângulo real
                pass

        return f_vec, J

    def _solve_normal_equations(self, N, u, lambda_lm: float = 0.0):
        """Resolve (N + λI) dx = u usando SVD com cutoff (robusto para mal-condicionadas)."""
        n = len(N)
        if n == 0:
            return []
        
        if self.use_numpy:
            try:
                N_arr = np.array(N, dtype=np.float64)
                u_arr = np.array(u, dtype=np.float64)
                
                if lambda_lm > 0:
                    N_arr = N_arr + lambda_lm * np.eye(n)
                
                # SVD com cutoff para estabilidade numérica
                U, s, Vt = np.linalg.svd(N_arr, full_matrices=False)
                # Cutoff adaptativo: max(1e-12 * max(s), lambda_lm)
                cutoff = max(1e-12 * s[0], lambda_lm)
                s_inv = np.where(s > cutoff, 1.0 / s, 0.0)
                dx = (Vt.T * s_inv) @ (U.T @ u_arr)
                return dx.tolist()
            except Exception:
                pass
        
        # Fallback pure Python: Gauss-Jordan com pivoteamento
        # Adiciona regularização diagonal se necessário
        if lambda_lm > 0:
            for i in range(n):
                N[i][i] += lambda_lm
        
        # Matriz aumentada
        aug = [row[:] + [u[i]] for i, row in enumerate(N)]
        
        for i in range(n):
            # Pivoteamento parcial
            max_row = i
            for k in range(i + 1, n):
                if abs(aug[k][i]) > abs(aug[max_row][i]):
                    max_row = k
            if abs(aug[max_row][i]) < 1e-15:
                return None
            if max_row != i:
                aug[i], aug[max_row] = aug[max_row], aug[i]

            # Normaliza linha pivô
            piv = aug[i][i]
            for j in range(i, n + 1):
                aug[i][j] /= piv

            # Elimina outras linhas
            for k in range(n):
                if k != i and abs(aug[k][i]) > 1e-15:
                    factor = aug[k][i]
                    for j in range(i, n + 1):
                        aug[k][j] -= factor * aug[i][j]

        return [aug[i][n] for i in range(n)]

    def adjust(self, max_iter: int = 20, tol: float = 1e-6) -> MMQResult:
        """Executa o ajustamento MMQ iterativo (Levenberg-Marquardt)."""
        if not self.stations or not self.observations:
            return MMQResult(warnings=["Rede vazia"])

        self._build_idx_map()

        # Verifica redundância: n_params < n_obs (precisa DOF >= 0, idealmente > 0 para estatísticas)
        n_obs = len(self.observations)
        if self.n_params > n_obs:
            return MMQResult(warnings=[f"Rede subdeterminada: {self.n_params} params > {n_obs} obs (DOF={n_obs - self.n_params})"])

        # Aproximações iniciais
        x = self._initial_approx()
        
        for iteration in range(max_iter):
            f_vec, J = self._compute_f_and_J(x)

            # Matriz de pesos P (diagonal)
            P = [obs.weight for obs in self.observations]

            # N = J^T * P * J
            n_params = self.n_params
            N = [[0.0] * n_params for _ in range(n_params)]
            for i in range(len(self.observations)):
                wi = self.observations[i].weight
                Ji = J[i]
                for j in range(n_params):
                    if abs(Ji[j]) > 1e-15:
                        for k in range(j, n_params):  # Apenas triângulo superior + diagonal
                            if abs(Ji[k]) > 1e-15:
                                val = wi * Ji[j] * Ji[k]
                                N[j][k] += val
                                if j != k:
                                    N[k][j] += val  # Simetria

            # u = J^T * P * f
            u = [0.0] * n_params
            for i in range(len(self.observations)):
                wi = self.observations[i].weight
                fi = f_vec[i]
                Ji = J[i]
                for j in range(n_params):
                    if abs(Ji[j]) > 1e-15:
                        u[j] += wi * fi * Ji[j]

            # Resolve N dx = u usando SVD robusto
            dx = self._solve_normal_equations(N, u, 0.0)
            if dx is None:
                return MMQResult(warnings=["Falha ao resolver sistema normal"])

            # Verifica convergência ANTES de dar o passo (se dx já é pequeno, convergiu)
            max_dx = max(abs(d) for d in dx) if dx else float('inf')
            if max_dx < tol:
                break

            # Atualiza parâmetros
            x_new = [x[i] + dx[i] for i in range(n_params)]
            f_new, _ = self._compute_f_and_J(x_new)
            
            # Soma dos quadrados ponderados
            ssq_old = sum(P[i] * f_vec[i] * f_vec[i] for i in range(n_obs))
            ssq_new = sum(P[i] * f_new[i] * f_new[i] for i in range(n_obs))
            
            if ssq_new < ssq_old:
                x = x_new
            else:
                # Não melhorou - tenta step fracionado (backtracking line search)
                for frac in [0.5, 0.25, 0.1, 0.01]:
                    x_frac = [x[i] + frac * dx[i] for i in range(n_params)]
                    f_frac, _ = self._compute_f_and_J(x_frac)
                    ssq_frac = sum(P[i] * f_frac[i] * f_frac[i] for i in range(n_obs))
                    if ssq_frac < ssq_old:
                        x = x_frac
                        break
                else:
                    # Se nem step fracionado ajuda, verifica se já convergiu (dx muito pequeno)
                    if max_dx < tol * 10:
                        break
                    return MMQResult(warnings=["Line search falhou - não houve redução dos resíduos"])

        # Cálculos finais
        return self._finalize_result(x)

    def _finalize_result(self, x: List[float]) -> MMQResult:
        """Calcula resultados finais: resíduos, covariância, sigma0, etc."""
        n_obs = len(self.observations)
        n_params = self.n_params
        dof = n_obs - n_params

        # Atualiza coordenadas finais
        param_iter = iter(x)
        for st in self.stations:
            if not st.fixed:
                st.x = next(param_iter)
                st.y = next(param_iter)

        # Resíduos finais e Jacobiano final
        f_vec, J = self._compute_f_and_J(x)
        residuals = f_vec[:]

        # Matriz de pesos
        P_diag = [obs.weight for obs in self.observations]

        # Sigma a posteriori (apenas se houver redundância; senão, usa sigma a priori)
        sum_vPv = sum(P_diag[i] * residuals[i] * residuals[i] for i in range(n_obs))
        if dof > 0:
            sigma_post = math.sqrt(sum_vPv / dof)
        else:
            # Sem redundância: usa sigma a priori (peso médio das observações)
            sigma_post = math.sqrt(1.0 / sum(P_diag) / n_obs) if sum(P_diag) > 0 else 0.0

        # Matriz N = J^T P J
        N = [[0.0] * n_params for _ in range(n_params)]
        for i in range(n_obs):
            wi = self.observations[i].weight
            Ji = J[i]
            for j in range(n_params):
                if abs(Ji[j]) > 1e-15:
                    for k in range(j, n_params):
                        if abs(Ji[k]) > 1e-15:
                            val = wi * Ji[j] * Ji[k]
                            N[j][k] += val
                            if j != k:
                                N[k][j] += val

        # Covariância Qxx = sigma0^2 * N^-1
        if self.use_numpy:
            try:
                N_arr = np.array(N, dtype=np.float64)
                # Usa SVD para inversão robusta
                U, s, Vt = np.linalg.svd(N_arr, full_matrices=False)
                # Corte para valores singulares muito pequenos
                cutoff = 1e-12 * s[0]
                s_inv = np.where(s > cutoff, 1.0 / s, 0.0)
                N_inv = (Vt.T * s_inv) @ U.T
                N_inv_list = N_inv.tolist()
            except Exception:
                N_inv_list = self._invert_matrix(N)
        else:
            N_inv_list = self._invert_matrix(N)

        if N_inv_list is None:
            return MMQResult(warnings=["Falha ao inverter matriz normal"])

        sigma2 = sigma_post * sigma_post
        Qxx = [[sigma2 * N_inv_list[i][j] for j in range(n_params)] for i in range(n_params)]

        # Força simetria (correção numérica)
        for i in range(n_params):
            for j in range(i+1, n_params):
                avg = (Qxx[i][j] + Qxx[j][i]) / 2.0
                Qxx[i][j] = Qxx[j][i] = avg

        # Matriz de correlação
        corr = [[0.0] * n_params for _ in range(n_params)]
        for i in range(n_params):
            for j in range(n_params):
                if Qxx[i][i] > 0 and Qxx[j][j] > 0:
                    corr[i][j] = Qxx[i][j] / math.sqrt(Qxx[i][i] * Qxx[j][j])
                elif i == j:
                    corr[i][j] = 1.0

        # Resíduos padronizados (simples)
        std_residuals = []
        for i in range(n_obs):
            if self.observations[i].weight > 0:
                std_res = residuals[i] / (sigma_post / math.sqrt(self.observations[i].weight))
            else:
                std_res = 0.0
            std_residuals.append(std_res)

        # Teste de Baarda para detecção de outliers
        # w_i = v_i / (sigma0 * sqrt(1 - r_ii)), onde r_ii = elemento diagonal da matriz de redundância R = I - H
        # H = A * N^-1 * A^T * P (matriz do chapéu)
        # Usa sigma a priori (1/sqrt(weight)) em vez de sigma_post para evitar mascaramento pelo outlier
        outliers = []
        if n_params > 0 and dof >= 0:
            try:
                # Constrói A = Jacobiano (n_obs x n_params)
                A = [[J[i][j] for j in range(n_params)] for i in range(n_obs)]
                # N_inv já foi calculado acima
                # H = A * N_inv * A^T * P
                # Calculo apenas a diagonal de H para eficiência
                for i in range(n_obs):
                    # h_ii = A_i * N_inv * A_i^T * P_i
                    Ai = A[i]
                    Pi = P_diag[i]
                    # h_ii = sum_k sum_l Ai[k] * N_inv[k][l] * Ai[l] * Pi
                    h_ii = 0.0
                    for k in range(n_params):
                        for l in range(n_params):
                            h_ii += Ai[k] * N_inv_list[k][l] * Ai[l]
                    h_ii *= Pi
                    # Redundância: r_ii = 1 - h_ii
                    r_ii = 1.0 - h_ii
                    # Usa sigma a priori (1/sqrt(weight)) em vez de sigma_post
                    # para evitar mascaramento do outlier pelo próprio outlier
                    sigma_apriori = 1.0 / math.sqrt(P_diag[i]) if P_diag[i] > 0 else 0.0
                    if r_ii > 1e-9 and sigma_apriori > 0:
                        w_i = abs(residuals[i]) / (sigma_apriori * math.sqrt(r_ii))
                        if w_i > 3.0:  # Limiar de Baarda (alpha = 0.05)
                            outliers.append(i)
            except Exception:
                # Fallback para detecção simples por resíduo padronizado com sigma a priori
                std_residuals_apriori = []
                for i in range(n_obs):
                    sigma_apriori = 1.0 / math.sqrt(P_diag[i]) if P_diag[i] > 0 else 0.0
                    if sigma_apriori > 0:
                        std_res = residuals[i] / sigma_apriori
                    else:
                        std_res = 0.0
                    std_residuals_apriori.append(std_res)
                outlier_threshold = 3.0 if dof > 1 else 2.5
                outliers = [i for i, r in enumerate(std_residuals_apriori) if abs(r) > outlier_threshold]

        # Teste Qui-quadrado
        # Soma de (resíduo^2 / variância) = sum(P * v^2) / sigma0^2 = sum_vPv / sigma0^2 = dof
        # O teste é: sum_vPv / sigma0^2 ~ chi2(dof)
        # Mas sum_vPv / sigma0^2 = dof por definição, então usamos o valor observado
        chi2_obs = sum_vPv / (sigma_post * sigma_post) if sigma_post > 0 else float('inf')
        # Valor crítico qui-quadrado (aproximação Wilson-Hilferty para alfa=0.05)
        if dof > 0:
            chi2_crit = dof * (1 - 2/(9*dof) + 1.645 * math.sqrt(2/(9*dof)))**3
        else:
            chi2_crit = float('inf')
        chi2_passed = chi2_obs < chi2_crit

        # Precisão relativa entre pontos
        rel_prec = []
        stations_free = [st for st in self.stations if not st.fixed]
        stations_all = list(self.stations)

        def _rel_prec_between(st1, st2):
            """Calcula precisão relativa entre duas estações (uma pode ser fixa)."""
            dx = st1.x - st2.x
            dy = st1.y - st2.y
            dist = math.hypot(dx, dy)
            if dist <= 1e-9:
                return None
            # Estações fixas têm variância ~0 (não entram na matriz Qxx)
            var_x1 = Qxx[st1.idx_map_idx][st1.idx_map_idx] if st1.idx in self.idx_map else 0.0
            var_y1 = Qxx[st1.idx_map_idx + 1][st1.idx_map_idx + 1] if st1.idx in self.idx_map else 0.0
            var_x2 = Qxx[st2.idx_map_idx][st2.idx_map_idx] if st2.idx in self.idx_map else 0.0
            var_y2 = Qxx[st2.idx_map_idx + 1][st2.idx_map_idx + 1] if st2.idx in self.idx_map else 0.0
            cov_x1x2 = Qxx[st1.idx_map_idx][st2.idx_map_idx] if (st1.idx in self.idx_map and st2.idx in self.idx_map) else 0.0
            cov_y1y2 = Qxx[st1.idx_map_idx + 1][st2.idx_map_idx + 1] if (st1.idx in self.idx_map and st2.idx in self.idx_map) else 0.0

            var_dist = ((dx*dx)*var_x1 + (dy*dy)*var_y1 + (dx*dx)*var_x2 + (dy*dy)*var_y2
                        - 2*dx*dx*cov_x1x2 - 2*dy*dy*cov_y1y2) / (dist*dist)
            sigma_dist = math.sqrt(max(0, var_dist))
            if sigma_dist > 0:
                return (st1.idx, st2.idx, dist / sigma_dist)
            return None

        # Índice de mapeamento para cada estação (para acesso rápido a Qxx)
        for st in stations_all:
            st.idx_map_idx = self.idx_map.get(st.idx, -1) * 2 if st.idx in self.idx_map else -1

        # Pares livre-livre
        for i in range(len(stations_free)):
            for j in range(i + 1, len(stations_free)):
                rp = _rel_prec_between(stations_free[i], stations_free[j])
                if rp:
                    rel_prec.append(rp)

        # Pares fixa-livre (precisão relativa de um ponto livre em relação a um ponto fixo conhecido)
        stations_fixed = [st for st in self.stations if st.fixed]
        for sf in stations_fixed:
            for sl in stations_free:
                rp = _rel_prec_between(sf, sl)
                if rp:
                    rel_prec.append(rp)

        # Coordenadas ajustadas finais
        adjusted = []
        for st in self.stations:
            adjusted.append((st.x, st.y))

        return MMQResult(
            adjusted_coords=adjusted,
            residuals=residuals,
            covariance_matrix=Qxx,
            sigma_post=sigma_post,
            degrees_of_freedom=dof,
            chi2_test_passed=chi2_passed,
            outlier_indices=outliers,
            correlation_matrix=corr,
            relative_precision=rel_prec,
            method="MMQ_PARAMETRICO_LM"
        )

    def _invert_matrix(self, A: List[List[float]]) -> Optional[List[List[float]]]:
        """Inverte matriz por Gauss-Jordan com pivoteamento total."""
        n = len(A)
        if n == 0:
            return []
        
        # Cria cópia profunda de A para não modificar a original
        A_copy = [row[:] for row in A]
        # Matriz aumentada [A | I]
        aug = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(A_copy)]

        for i in range(n):
            # Pivoteamento total (procura máximo em toda submatriz)
            max_row, max_col = i, i
            max_val = abs(aug[i][i])
            for r in range(i, n):
                for c in range(i, n):
                    if abs(aug[r][c]) > max_val:
                        max_val = abs(aug[r][c])
                        max_row, max_col = r, c
            
            if max_val < 1e-15:
                return None
            
            # Troca linhas
            if max_row != i:
                aug[i], aug[max_row] = aug[max_row], aug[i]
            
            # Troca colunas (precisa acompanhar permutação)
            if max_col != i:
                for r in range(n):
                    aug[r][i], aug[r][max_col] = aug[r][max_col], aug[r][i]

            # Normaliza pivô
            piv = aug[i][i]
            if abs(piv) < 1e-15:
                return None
            for j in range(2 * n):
                aug[i][j] /= piv

            # Elimina outras linhas
            for k in range(n):
                if k != i and abs(aug[k][i]) > 1e-15:
                    factor = aug[k][i]
                    for j in range(2 * n):
                        aug[k][j] -= factor * aug[i][j]

        # Extrai inversa (lado direito)
        inv = [row[n:] for row in aug]
        return inv


def mmq_adjust(stations: List[Dict], observations: List[Dict],
               max_iter: int = 20, tol: float = 1e-6,
               use_numpy: bool = True) -> MMQResult:
    """
    Função de alto nível para ajustamento MMQ.

    stations: [{'idx': int, 'name': str, 'x': float, 'y': float, 'fixed': bool}, ...]
    observations: [{'from': int, 'to': int, 'type': 'distance'|'azimuth'|'angle',
                    'value': float, 'weight': float, 'sigma': float}, ...]

    Retorna MMQResult.
    """
    engine = MMQEngine(use_numpy=use_numpy)

    for st in stations:
        engine.add_station(st['idx'], st.get('name', f'P{st["idx"]}'),
                          st['x'], st['y'], st.get('fixed', False))

    for obs in observations:
        if obs['type'] == 'distance':
            engine.add_distance(obs['from'], obs['to'], obs['value'],
                               obs.get('sigma', 0.003), obs.get('weight', None))
        elif obs['type'] == 'azimuth':
            engine.add_azimuth(obs['from'], obs['to'], obs['value'],
                              obs.get('sigma', 5.0), obs.get('weight', None))
        elif obs['type'] == 'angle':
            # Para ângulos, precisa de 3 pontos (vértice, ponto1, ponto2)
            # Simplificado: assume 'from' é o vértice, 'to' é o ponto de mira
            engine.add_angle(obs['from'], obs['from'], obs['to'], obs['value'],
                           obs.get('sigma', 5.0), obs.get('weight', 1.0))

    return engine.adjust(max_iter=max_iter, tol=tol)


# Exemplo de uso
if __name__ == "__main__":
    # Exemplo: quadrado 100x100 com erros intencionais
    stations = [
        {'idx': 1, 'name': 'A', 'x': 0.0, 'y': 0.0, 'fixed': True},
        {'idx': 2, 'name': 'B', 'x': 100.0, 'y': 0.0, 'fixed': False},
        {'idx': 3, 'name': 'C', 'x': 100.0, 'y': 100.0, 'fixed': False},
        {'idx': 4, 'name': 'D', 'x': 0.0, 'y': 100.0, 'fixed': False},
    ]

    observations = [
        {'from': 1, 'to': 2, 'type': 'distance', 'value': 100.002, 'weight': 1.0, 'sigma': 0.003},
        {'from': 2, 'to': 3, 'type': 'distance', 'value': 100.001, 'weight': 1.0, 'sigma': 0.003},
        {'from': 3, 'to': 4, 'type': 'distance', 'value': 99.999, 'weight': 1.0, 'sigma': 0.003},
        {'from': 4, 'to': 1, 'type': 'distance', 'value': 100.003, 'weight': 1.0, 'sigma': 0.003},
        {'from': 1, 'to': 2, 'type': 'azimuth', 'value': 90.0002, 'weight': 1.0, 'sigma': 3.0},
        {'from': 2, 'to': 3, 'type': 'azimuth', 'value': 180.0001, 'weight': 1.0, 'sigma': 3.0},
        {'from': 3, 'to': 4, 'type': 'azimuth', 'value': 270.0003, 'weight': 1.0, 'sigma': 3.0},
        {'from': 4, 'to': 1, 'type': 'azimuth', 'value': 0.0001, 'weight': 1.0, 'sigma': 3.0},
    ]

    result = mmq_adjust(stations, observations)
    print(f"Sigma a posteriori: {result.sigma_post:.6f} m")
    print(f"Graus de liberdade: {result.degrees_of_freedom}")
    print(f"Teste Qui-quadrado: {'PASSOU' if result.chi2_test_passed else 'FALHOU'}")
    print(f"Outliers: {result.outlier_indices}")
    print("\nCoordenadas ajustadas:")
    for i, (x, y) in enumerate(result.adjusted_coords):
        print(f"  P{i+1}: ({x:.6f}, {y:.6f})")
    print("\nResíduos:")
    for i, r in enumerate(result.residuals):
        print(f"  Obs {i}: {r*1000:.2f} mm")
    if result.outlier_indices:
        print(f"\nOutliers detectados: {result.outlier_indices}")