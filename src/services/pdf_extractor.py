"""
Service d'extraction de données depuis des fichiers PDF
Utilise pdfplumber pour extraire les tableaux
"""
import pdfplumber
import pandas as pd
from typing import List, Dict, Any, Optional
from pathlib import Path
import re

class PDFExtractor:
    """Classe pour extraire les données des fichiers PDF"""
    
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
        self.tables_data = []
        self.text_data = ""
    
    def extract_all(self) -> Dict[str, Any]:
        """Extraire tout le contenu du PDF"""
        result = {
            'filename': self.pdf_path.name,
            'pages': [],
            'tables': [],
            'metadata': {}
        }
        
        with pdfplumber.open(str(self.pdf_path)) as pdf:
            result['metadata']['total_pages'] = len(pdf.pages)
            
            for i, page in enumerate(pdf.pages, 1):
                page_data = {
                    'page_number': i,
                    'text': page.extract_text(),
                    'tables': []
                }
                
                # Extraire les tableaux de la page
                tables = page.extract_tables()
                for j, table in enumerate(tables, 1):
                    if table and len(table) > 1:
                        # Convertir en DataFrame
                        df = self._table_to_dataframe(table)
                        if df is not None and not df.empty:
                            table_info = {
                                'page': i,
                                'table_number': j,
                                'dataframe': df,
                                'rows': len(df),
                                'columns': len(df.columns)
                            }
                            page_data['tables'].append(table_info)
                            result['tables'].append(table_info)
                
                result['pages'].append(page_data)
        
        return result
    
    def _table_to_dataframe(self, table: List[List]) -> Optional[pd.DataFrame]:
        """Convertir un tableau brut en DataFrame pandas"""
        if not table or len(table) < 2:
            return None
        
        try:
            # La première ligne est généralement l'en-tête
            headers = table[0]
            data = table[1:]
            
            # Nettoyer les en-têtes
            headers = [self._clean_text(str(h)) if h else f"Col_{i}" 
                      for i, h in enumerate(headers)]
            
            # Créer le DataFrame
            df = pd.DataFrame(data, columns=headers)
            
            # Nettoyer les valeurs
            for col in df.columns:
                df[col] = df[col].apply(lambda x: self._clean_text(str(x)) if x else None)
            
            # Supprimer les lignes complètement vides
            df = df.dropna(how='all')
            
            return df
        except Exception as e:
            print(f"Erreur lors de la conversion en DataFrame: {e}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Nettoyer le texte extrait"""
        if not text or text == 'None':
            return ''
        
        # Supprimer les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        # Supprimer les espaces en début et fin
        text = text.strip()
        
        return text
    
    def identify_table_type(self, df: pd.DataFrame) -> str:
        """Identifier le type de tableau basé sur les colonnes"""
        if df is None or df.empty:
            return 'unknown'
        
        columns_str = ' '.join([str(col).lower() for col in df.columns])
        
        # Patterns pour identifier les types de tableaux
        patterns = {
            'loans': ['prêt', 'loan', 'créancier', 'montant', 'devise', 'taux'],
            'schedule': ['échéance', 'principal', 'intérêt', 'date', 'remboursement'],
            'payments': ['paiement', 'règlement', 'payment', 'payé'],
            'debt_stock': ['encours', 'dette', 'stock', 'debt'],
            'service': ['service', 'debt service'],
            'creditors': ['créancier', 'creditor', 'institution', 'prêteur']
        }
        
        max_score = 0
        table_type = 'unknown'
        
        for type_name, keywords in patterns.items():
            score = sum(1 for keyword in keywords if keyword in columns_str)
            if score > max_score:
                max_score = score
                table_type = type_name
        
        return table_type if max_score > 0 else 'unknown'
    
    def suggest_table_mapping(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Suggérer un mapping vers les tables de la base de données"""
        table_type = self.identify_table_type(df)
        
        mappings = {
            'loans': {
                'target_table': 'loans',
                'suggested_columns': {
                    'loan_reference': ['référence', 'reference', 'ref', 'code'],
                    'principal_amount': ['montant', 'amount', 'principal'],
                    'currency_code': ['devise', 'currency', 'monnaie'],
                    'interest_rate': ['taux', 'rate', 'intérêt'],
                    'contract_date': ['date', 'date contrat', 'contract date']
                }
            },
            'schedule': {
                'target_table': 'payment_schedule',
                'suggested_columns': {
                    'due_date': ['date', 'échéance', 'due date'],
                    'principal_due': ['principal', 'capital'],
                    'interest_due': ['intérêt', 'interest', 'intérêts']
                }
            },
            'debt_stock': {
                'target_table': 'loans',
                'suggested_columns': {
                    'principal_amount': ['encours', 'stock', 'montant', 'amount']
                }
            }
        }
        
        return {
            'table_type': table_type,
            'target_table': mappings.get(table_type, {}).get('target_table', 'unknown'),
            'suggested_mappings': mappings.get(table_type, {}).get('suggested_columns', {}),
            'confidence': 'high' if table_type in mappings else 'low'
        }


def extract_pdf_to_excel(pdf_path: str, output_dir: str = "output") -> List[str]:
    """Extraire les tableaux d'un PDF et les sauvegarder en fichiers Excel"""
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()
    
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    excel_files = []
    
    for i, table_info in enumerate(result['tables'], 1):
        df = table_info['dataframe']
        filename = f"{result['filename'].stem}_table_{i}_page_{table_info['page']}.xlsx"
        filepath = output_path / filename
        
        df.to_excel(filepath, index=False)
        excel_files.append(str(filepath))
        print(f"✓ Tableau {i} exporté: {filename}")
    
    return excel_files


if __name__ == "__main__":
    # Test du module
    pdf_path = "/home/alannmatis/Sample_Dette.pdf"
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()
    
    print(f"Fichier: {result['filename']}")
    print(f"Pages: {result['metadata']['total_pages']}")
    print(f"Tableaux trouvés: {len(result['tables'])}")
    
    for table_info in result['tables']:
        print(f"\nTableau sur page {table_info['page']}:")
        print(f"  Dimensions: {table_info['rows']} x {table_info['columns']}")
        mapping = extractor.suggest_table_mapping(table_info['dataframe'])
        print(f"  Type suggéré: {mapping['table_type']}")
        print(f"  Table cible: {mapping['target_table']}")
