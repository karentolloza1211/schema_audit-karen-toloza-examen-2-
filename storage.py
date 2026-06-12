import json
import os

# Define the file name where data will be stored
DATA_FILE = "loteria_data.json"

def load_data():
    """
    Loads data from the JSON file. 
    If the file does not exist, it returns a default dictionary structure.
    """
    if not os.path.exists(DATA_FILE):
        return {
            "loteria": {"fecha": "", "rango_numeros": {"min": 1, "max": 49}, "cantidad_numeros": 6, "numeros_ganadores": []},
            "boletos": [],
            "resultados": {"total_boletos": 0, "boletos_ganadores": 0, "mayor_aciertos": 0, "premio_mayor": "None"},
            "historial_juegos": []
        }
    
    # Open the file in read mode ('r')
    with open(DATA_FILE, 'r', encoding='utf-8') as file:
        return json.load(file)

def save_data(data):
    """
    Saves the modified data dictionary back into the JSON file with nice indentation.
    """
    # Open the file in write mode ('w') which overwrites the previous state
    with open(DATA_FILE, 'w', encoding='utf-8') as file:
        json.dump(data, file, indent=2, ensure_ascii=False)