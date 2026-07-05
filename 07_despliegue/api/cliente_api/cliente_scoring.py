"""
Cliente de prueba para la API de scoring.
"""
import requests
import json
from pathlib import Path

API_URL = "http://127.0.0.1:8000"
PAYLOAD_PATH = Path(__file__).parent.parent / "test_payload.json"


def test_health():
    """Prueba el endpoint de salud."""
    print("\n=== TEST HEALTH ===")
    response = requests.get(f"{API_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200


def test_debug():
    """Prueba el endpoint de debug."""
    print("\n=== TEST DEBUG ===")
    response = requests.get(f"{API_URL}/debug")
    print(f"Status: {response.status_code}")
    result = response.json()
    print(f"Status: {result.get('status')}")
    print(f"Python version: {result.get('python_version')}")
    if result.get('status') == 'OK':
        print(f"Input columns: {result.get('input_columns_detected')}")
        print(f"Output columns: {result.get('output_columns_detected')}")
        print(f"Sample output: {result.get('sample_output')}")
    else:
        print(f"Error: {result.get('engine_error')}")
    return result.get('status') == 'OK'


def test_predict():
    """Prueba el endpoint de predicción."""
    print("\n=== TEST PREDICT ===")
    
    # Cargar payload
    with open(PAYLOAD_PATH, 'r', encoding='utf-8') as f:
        payload = json.load(f)
    
    print(f"Payload: {json.dumps(payload, indent=2, ensure_ascii=False)}")
    
    # Hacer la petición
    response = requests.post(
        f"{API_URL}/predict",
        json=payload,
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
    else:
        print(f"Error: {response.text}")
    
    return response.status_code == 200


if __name__ == "__main__":
    print("=" * 50)
    print("CLIENTE DE PRUEBA - API SCORING DE RIESGOS")
    print("=" * 50)
    
    # Ejecutar pruebas
    health_ok = test_health()
    debug_ok = test_debug()
    predict_ok = test_predict()
    
    # Resumen
    print("\n" + "=" * 50)
    print("RESUMEN")
    print("=" * 50)
    print(f"Health: {'✓' if health_ok else '✗'}")
    print(f"Debug: {'✓' if debug_ok else '✗'}")
    print(f"Predict: {'✓' if predict_ok else '✗'}")
    
    if health_ok and debug_ok and predict_ok:
        print("\n✓ Todos los tests pasaron correctamente")
    else:
        print("\n✗ Algunos tests fallaron")
