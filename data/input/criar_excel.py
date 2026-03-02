#!/usr/bin/env python3
"""
Script para criar planilha Excel de exemplo.
"""

import pandas as pd
from pathlib import Path

# Dados de exemplo
data = {
    'numero': [
        '5511999999999',
        '5511888888888', 
        '5511777777777',
        '5511666666666',
        '5511555555555'
    ],
    'nome': [
        'João Silva',
        'Maria Santos',
        'Pedro Oliveira',
        'Ana Costa',
        'Carlos Lima'
    ],
    'empresa': [
        'Tech Corp',
        'Innovate SA',
        'Global Tech',
        'Digital Solutions',
        'Future Inc'
    ],
    'vencimento': [
        '2024-12-31',
        '2024-11-30',
        '2024-10-15',
        '2024-09-20',
        '2024-08-10'
    ],
    'valor': [
        1500.50,
        2200.00,
        1800.75,
        950.25,
        3200.00
    ]
}

# Cria DataFrame
df = pd.DataFrame(data)

# Cria diretório se não existir
dir_path = Path('data/input')
dir_path.mkdir(parents=True, exist_ok=True)

# Salva como Excel
output_path = dir_path / 'contatos.xlsx'
df.to_excel(output_path, index=False, sheet_name='Contatos')

print(f"[OK] Planilha criada com sucesso: {output_path}")
print(f"[INFO] Total de registros: {len(df)}")
print("\n[DADOS] Dados da planilha:")
print(df.to_string())