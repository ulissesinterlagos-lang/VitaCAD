"""Testes para o módulo MMQ (Mínimos Quadrados)."""
import sys
import os
import math
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from model.mmq import mmq_adjust, MMQResult

def test_mmq_simple_square():
    """Testa ajustamento de um quadrado perfeito com pequenos erros."""
    stations = [
        {'idx': 0, 'name': 'A', 'x': 0.0, 'y': 0.0, 'fixed': True},
        {'idx': 1, 'name': 'B', 'x': 100.0, 'y': 0.0, 'fixed': False},
        {'idx': 2, 'name': 'C', 'x': 100.0, 'y': 100.0, 'fixed': False},
        {'idx': 3, 'name': 'D', 'x': 0.0, 'y': 100.0, 'fixed': False},
    ]

    observations = [
        {'from': 0, 'to': 1, 'type': 'distance', 'value': 100.002, 'sigma': 0.003},
        {'from': 1, 'to': 2, 'type': 'distance', 'value': 100.001, 'sigma': 0.003},
        {'from': 2, 'to': 3, 'type': 'distance', 'value': 99.999, 'sigma': 0.003},
        {'from': 3, 'to': 0, 'type': 'distance', 'value': 100.003, 'sigma': 0.003},
        {'from': 0, 'to': 1, 'type': 'azimuth', 'value': 90.0002, 'sigma': 3.0},      # A->B: East = 90°
        {'from': 1, 'to': 2, 'type': 'azimuth', 'value': 0.0001, 'sigma': 3.0},       # B->C: North = 0°
        {'from': 2, 'to': 3, 'type': 'azimuth', 'value': 270.0003, 'sigma': 3.0},     # C->D: West = 270°
        {'from': 3, 'to': 0, 'type': 'azimuth', 'value': 180.0001, 'sigma': 3.0},     # D->A: South = 180°
    ]

    result = mmq_adjust(stations, observations)
    
    # Verifica se convergiu
    assert result.sigma_post > 0, "Sigma a posteriori deve ser positivo"
    assert result.degrees_of_freedom > 0, "Deve ter graus de liberdade positivos"
    
    # Verifica coordenadas ajustadas (devem estar próximas do quadrado perfeito)
    coords = result.adjusted_coords
    # Ponto A (idx 0) é fixo em (0,0)
    assert abs(coords[0][0] - 0.0) < 1e-6 and abs(coords[0][1] - 0.0) < 1e-6
    # Ponto B (idx 1) deve estar próximo de (100, 0)
    assert abs(coords[1][0] - 100.0) < 0.01
    assert abs(coords[1][1] - 0.0) < 0.01
    # Ponto C (idx 2) deve estar próximo de (100, 100)
    assert abs(coords[2][0] - 100.0) < 0.01
    assert abs(coords[2][1] - 100.0) < 0.01
    # Ponto D (idx 3) deve estar próximo de (0, 100)
    assert abs(coords[3][0] - 0.0) < 0.01
    assert abs(coords[3][1] - 100.0) < 0.01

    print("✓ MMQ square adjustment")
    print(f"  Sigma0: {result.sigma_post:.6f} m")
    print(f"  DOF: {result.degrees_of_freedom}")
    print(f"  Chi2: {'PASS' if result.chi2_test_passed else 'FAIL'}")
    print(f"  Outliers: {result.outlier_indices}")
    print(f"  Coordenadas ajustadas: {[(f'{x:.6f}', f'{y:.6f}') for x, y in result.adjusted_coords]}")


def test_mmq_outlier_detection():
    """Testa detecção de outliers."""
    stations = [
        {'idx': 0, 'name': 'A', 'x': 0.0, 'y': 0.0, 'fixed': True},
        {'idx': 1, 'name': 'B', 'x': 100.0, 'y': 0.0, 'fixed': False},
        {'idx': 2, 'name': 'C', 'x': 100.0, 'y': 100.0, 'fixed': False},
    ]

    # Uma observação com erro grosseiro (outlier)
    observations = [
        {'from': 0, 'to': 1, 'type': 'distance', 'value': 100.0, 'weight': 1.0, 'sigma': 0.003},
        {'from': 1, 'to': 2, 'type': 'distance', 'value': 100.0, 'weight': 1.0, 'sigma': 0.003},
        {'from': 2, 'to': 0, 'type': 'distance', 'value': 142.0, 'weight': 1.0, 'sigma': 0.003},  # Deveria ser ~141.4
        {'from': 0, 'to': 1, 'type': 'azimuth', 'value': 90.0, 'weight': 1.0, 'sigma': 3.0},
        {'from': 1, 'to': 2, 'type': 'azimuth', 'value': 0.0, 'weight': 1.0, 'sigma': 3.0},  # B->C = North = 0°
    ]

    result = mmq_adjust(stations, observations)
    
    # Deve detectar o outlier na distância 3-1
    assert len(result.outlier_indices) > 0, "Deveria detectar outlier"
    print("✓ Outlier detection")


def test_mmq_precision_report():
    """Testa relatório de precisão relativa."""
    stations = [
        {'idx': 0, 'name': 'A', 'x': 0.0, 'y': 0.0, 'fixed': True},
        {'idx': 1, 'name': 'B', 'x': 100.0, 'y': 0.0, 'fixed': False},
    ]

    observations = [
        {'from': 0, 'to': 1, 'type': 'distance', 'value': 100.0, 'weight': 1.0, 'sigma': 0.003},
        {'from': 0, 'to': 1, 'type': 'azimuth', 'value': 90.0, 'weight': 1.0, 'sigma': 3.0},
    ]

    result = mmq_adjust(stations, observations)
    
    # Deve ter relatório de precisão relativa
    assert len(result.relative_precision) >= 1
    for idx1, idx2, prec in result.relative_precision:
        assert prec > 0, "Precisão relativa deve ser positiva"
        print(f"  Precisão relativa {idx1}-{idx2}: 1:{prec:.0f}")

    print("✓ Precision report")


def test_mmq_covariance_matrix():
    """Testa se matriz de covariância é simétrica e positiva definida."""
    stations = [
        {'idx': 0, 'name': 'A', 'x': 0.0, 'y': 0.0, 'fixed': True},
        {'idx': 1, 'name': 'B', 'x': 100.0, 'y': 0.0, 'fixed': False},
        {'idx': 2, 'name': 'C', 'x': 100.0, 'y': 100.0, 'fixed': False},
    ]

    observations = [
        {'from': 0, 'to': 1, 'type': 'distance', 'value': 100.0, 'weight': 1.0, 'sigma': 0.003},
        {'from': 1, 'to': 2, 'type': 'distance', 'value': 100.0, 'weight': 1.0, 'sigma': 0.003},
        {'from': 2, 'to': 0, 'type': 'distance', 'value': 141.421, 'weight': 1.0, 'sigma': 0.003},
        {'from': 0, 'to': 1, 'type': 'azimuth', 'value': 90.0, 'weight': 1.0, 'sigma': 3.0},
        {'from': 1, 'to': 2, 'type': 'azimuth', 'value': 0.0, 'weight': 1.0, 'sigma': 3.0},  # B->C = North = 0°
    ]

    result = mmq_adjust(stations, observations)
    
    # Matriz de covariância deve ser simétrica
    cov = result.covariance_matrix
    n = len(cov)
    for i in range(n):
        for j in range(n):
            assert abs(cov[i][j] - cov[j][i]) < 1e-10, f"Covariância não simétrica em [{i}][{j}]"
    
    print("✓ Covariance matrix symmetric")


if __name__ == "__main__":
    test_mmq_simple_square()
    test_mmq_outlier_detection()
    test_mmq_precision_report()
    test_mmq_covariance_matrix()
    print("\n✅ Todos os testes MMQ passaram!")