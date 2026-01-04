"""
Script d'analyse du fichier PDF Sample_Dette.pdf
pour comprendre sa structure et extraire les tableaux
"""
import pdfplumber
import pandas as pd
from pathlib import Path

def analyze_pdf(pdf_path):
    """Analyser un PDF et extraire les tableaux"""
    
    print(f"Analyse du fichier: {pdf_path}")
    print("=" * 80)
    
    with pdfplumber.open(pdf_path) as pdf:
        print(f"Nombre de pages: {len(pdf.pages)}")
        print()
        
        for i, page in enumerate(pdf.pages, 1):
            print(f"\n{'='*80}")
            print(f"PAGE {i}")
            print(f"{'='*80}")
            
            # Extraire le texte
            text = page.extract_text()
            if text:
                lines = text.split('\n')[:10]  # Premières lignes
                print("\nPremières lignes de texte:")
                for line in lines:
                    print(f"  {line}")
            
            # Extraire les tableaux
            tables = page.extract_tables()
            if tables:
                print(f"\nNombre de tableaux trouvés: {len(tables)}")
                
                for j, table in enumerate(tables, 1):
                    print(f"\n  Tableau {j}:")
                    print(f"  Dimensions: {len(table)} lignes x {len(table[0]) if table else 0} colonnes")
                    
                    # Afficher les premières lignes
                    if table:
                        df = pd.DataFrame(table[1:], columns=table[0] if table else None)
                        print(f"\n{df.head().to_string()}")
                        print()

if __name__ == "__main__":
    pdf_path = "/home/alannmatis/Sample_Dette.pdf"
    analyze_pdf(pdf_path)
