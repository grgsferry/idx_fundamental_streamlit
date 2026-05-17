import pandas as pd
import re
import os

def value_conversion(text):
    if pd.isna(text) or text == '':
        return None
    
    text = str(text).strip()
    text = text.replace(',', '')
    text = text.replace(' ', '')
    
    suffix_match = re.search(r'([KkMmBbTt])$', text)
    suffix = ''
    if suffix_match:
        suffix = suffix_match.group(1).upper()
        text = text[:-1]
    
    negative = False
    if text.startswith('(') and text.endswith(')'):
        negative = True
        text = text[1:-1]
    
    try:
        number = float(text)
    except ValueError:
        return None
    
    if suffix == 'K':
        result = number * 1000
    elif suffix == 'M':
        result = number * 1000000
    elif suffix == 'B':
        result = number * 1000000000
    elif suffix == 'T':
        result = number * 1000000000000
    else:
        result = number
    
    if negative:
        result = -result
    
    return result

root_dir = 'data'

# Loop semua item di root_dir
for item in os.listdir(root_dir):
    item_path = os.path.join(root_dir, item)
    # Jika item adalah folder (bukan file)
    if os.path.isdir(item_path):
        # Loop semua file dalam folder tersebut
        for filename in os.listdir(item_path):
            if filename.endswith('.csv') and not filename.endswith('_mod.csv'):
                file_path = os.path.join(item_path, filename)
                
                # Baca CSV dengan index kolom pertama
                df = pd.read_csv(file_path, index_col=0)
                
                # Konversi kolom bertipe object
                for col in df.columns:
                    if df[col].dtype == 'object':
                        df[col] = df[col].apply(value_conversion)
                
                # Transpose dan reset index
                df_long = df.T.reset_index()
                df_long = df_long.rename(columns={"index": "tahun"})
                
                # Simpan dengan nama baru (tambahkan _mod sebelum ekstensi)
                base, ext = os.path.splitext(filename)
                new_filename = f"{base}_mod{ext}"
                new_file_path = os.path.join(item_path, new_filename)
                df_long.to_csv(new_file_path, index=False)
                print(f"Proses selesai: {new_file_path}")