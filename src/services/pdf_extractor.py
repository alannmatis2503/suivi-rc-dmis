"""
Service d'extraction de données depuis des fichiers PDF
Extracteur robuste avec gestion avancée des tableaux
- Détection des titres de tableaux (Tableau, Table, Cuadro)
- Gestion des cellules fusionnées
- Reconstruction des en-têtes multi-lignes
- Nettoyage et structuration des données
"""
import pdfplumber
import pandas as pd
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import re
from dataclasses import dataclass
from enum import Enum


class TableType(Enum):
    """Types de tableaux reconnus"""
    LOANS = "loans"
    SCHEDULE = "schedule"
    PAYMENTS = "payments"
    DEBT_STOCK = "debt_stock"
    SERVICE = "service"
    CREDITORS = "creditors"
    INDICATORS = "indicators"
    UNKNOWN = "unknown"


@dataclass
class ExtractedTable:
    """Structure de données pour un tableau extrait"""
    title: str
    page: int
    table_number: int
    dataframe: pd.DataFrame
    raw_data: List[List]
    headers: List[str]
    table_type: TableType
    has_merged_cells: bool
    subtitle: Optional[str] = None
    unit: Optional[str] = None


class PDFExtractor:
    """
    Classe experte pour extraire les données des fichiers PDF
    avec gestion avancée des tableaux complexes
    """
    
    # Patterns multilingues pour détecter les titres de tableaux
    TABLE_TITLE_PATTERNS = [
        r'tableau\s*n[°º]?\s*\d+',      # Français: Tableau n°01
        r'table\s*n[°º]?\s*\d+',         # Anglais: Table n°01
        r'cuadro\s*n[°º]?\s*\d+',        # Espagnol: Cuadro n°01
        r'tableau\s+\d+',                 # Français: Tableau 01
        r'table\s+\d+',                   # Anglais: Table 01
        r'cuadro\s+\d+',                  # Espagnol: Cuadro 01
    ]
    
    # Patterns pour détecter les unités
    UNIT_PATTERNS = [
        r'\(\s*[Ee]n\s+([^)]+)\s*\)',           # (En milliards de FCFA)
        r'\(\s*[Ii]n\s+([^)]+)\s*\)',           # (In billions USD)
        r'\(\s*[Ee]n\s+([^)]+)\s*\)',           # (En %)
        r'en\s+(milliards?|millions?|%)',       # en milliards
    ]
    
    # Patterns pour détecter les textes espacés (T a b l e a u -> Tableau)
    SPACED_TEXT_PATTERNS = {
        'tableau': r't\s*a\s*b\s*l\s*e\s*a\s*u',
        'table': r't\s*a\s*b\s*l\s*e',
        'cuadro': r'c\s*u\s*a\s*d\s*r\s*o',
        'total': r't\s*o\s*t\s*a\s*l',
        'service': r's\s*e\s*r\s*v\s*i\s*c\s*e',
        'dette': r'd\s*e\s*t\s*t\s*e',
        'encours': r'e\s*n\s*c\s*o\s*u\s*r\s*s',
        'intérieur': r'i\s*n\s*t\s*[ée]\s*r\s*i\s*e\s*u\s*r',
        'extérieur': r'e\s*x\s*t\s*[ée]\s*r\s*i\s*e\s*u\s*r',
        'graphique': r'g\s*r\s*a\s*p\s*h\s*i\s*q\s*u\s*e',
        'evolution': r'[ée]\s*v\s*o\s*l\s*u\s*t\s*i\s*o\s*n',
        'indicateurs': r'i\s*n\s*d\s*i\s*c\s*a\s*t\s*e\s*u\s*r\s*s',
        'bilatéral': r'b\s*i\s*l\s*a\s*t\s*[ée]\s*r\s*a\s*l',
        'multilatéral': r'm\s*u\s*l\s*t\s*i\s*l\s*a\s*t\s*[ée]\s*r\s*a\s*l',
        'commercial': r'c\s*o\s*m\s*m\s*e\s*r\s*c\s*i\s*a\s*l',
        'principal': r'p\s*r\s*i\s*n\s*c\s*i\s*p\s*a\s*l',
        'intérêt': r'i\s*n\s*t\s*[ée]\s*r\s*[êe]\s*t',
        'catégorie': r'c\s*a\s*t\s*[ée]\s*g\s*o\s*r\s*i\s*e',
        'publique': r'p\s*u\s*b\s*l\s*i\s*q\s*u\s*e',
        'règlements': r'r\s*[èe]\s*g\s*l\s*e\s*m\s*e\s*n\s*t\s*s?',
        'milliards': r'm\s*i\s*l\s*l\s*i\s*a\s*r\s*d\s*s?',
        'fcfa': r'f\s*c\s*f\s*a',
    }
    
    def __init__(self, pdf_path: str):
        self.pdf_path = Path(pdf_path)
        self.tables_data: List[ExtractedTable] = []
        self.text_data = ""
        self._table_settings = self._get_optimal_table_settings()
    
    def _get_optimal_table_settings(self) -> Dict:
        """Configuration optimale pour l'extraction de tableaux"""
        return {
            "vertical_strategy": "lines",
            "horizontal_strategy": "lines",
            "intersection_tolerance": 10,
            "snap_tolerance": 5,
            "join_tolerance": 3,
            "edge_min_length": 3,
            "min_words_vertical": 1,
            "min_words_horizontal": 1,
        }
    
    def extract_all(self) -> Dict[str, Any]:
        """Extraire tout le contenu du PDF avec analyse avancée"""
        result = {
            'filename': self.pdf_path.name,
            'pages': [],
            'tables': [],
            'metadata': {},
            'extracted_tables': []  # Nouvelles structures ExtractedTable
        }
        
        with pdfplumber.open(str(self.pdf_path)) as pdf:
            result['metadata']['total_pages'] = len(pdf.pages)
            
            for i, page in enumerate(pdf.pages, 1):
                page_data = self._process_page(page, i)
                result['pages'].append(page_data)
                
                # Ajouter les tableaux trouvés
                for table_info in page_data['tables']:
                    result['tables'].append(table_info)
                    if 'extracted_table' in table_info:
                        result['extracted_tables'].append(table_info['extracted_table'])
        
        return result
    
    def _process_page(self, page, page_number: int) -> Dict[str, Any]:
        """Traiter une page du PDF"""
        page_data = {
            'page_number': page_number,
            'text': page.extract_text(),
            'tables': []
        }
        
        # Extraire le texte pour détecter les titres de tableaux
        page_text = page_data['text'] or ""
        table_titles = self._detect_table_titles(page_text)
        
        # Extraire les tableaux avec la stratégie optimale
        tables = self._extract_tables_from_page(page)
        
        for j, (raw_table, table_bbox) in enumerate(tables, 1):
            if raw_table and len(raw_table) > 1:
                # Vérifier si c'est un vrai tableau et non un graphique
                if not self._is_valid_data_table(raw_table):
                    continue
                
                # Calculer le score de qualité
                quality_score = self._get_table_quality_score(raw_table)
                
                # Ignorer les tableaux de mauvaise qualité (score < 0.55)
                if quality_score < 0.55:
                    continue
                
                # Trouver le titre correspondant
                title = self._find_matching_title(raw_table, table_titles, j)
                
                # Ignorer si c'est un graphique
                if self._is_graph_title(title):
                    continue
                
                # Analyser et nettoyer le tableau
                extracted_table = self._process_table(
                    raw_table, 
                    page_number, 
                    j, 
                    title,
                    page_text
                )
                
                if extracted_table and not extracted_table.dataframe.empty:
                    table_info = {
                        'page': page_number,
                        'table_number': j,
                        'title': extracted_table.title,
                        'dataframe': extracted_table.dataframe,
                        'rows': len(extracted_table.dataframe),
                        'columns': len(extracted_table.dataframe.columns),
                        'headers': extracted_table.headers,
                        'table_type': extracted_table.table_type.value,
                        'has_merged_cells': extracted_table.has_merged_cells,
                        'unit': extracted_table.unit,
                        'quality_score': quality_score,
                        'extracted_table': extracted_table
                    }
                    page_data['tables'].append(table_info)
        
        return page_data
    
    def _is_graph_title(self, title: str) -> bool:
        """Vérifier si le titre indique un graphique plutôt qu'un tableau"""
        if not title:
            return False
        title_lower = title.lower()
        graph_keywords = ['graphique', 'graph', 'gráfico', 'chart', 'figure', 'fig.']
        return any(kw in title_lower for kw in graph_keywords)
    
    def _is_valid_data_table(self, table: List[List]) -> bool:
        """Vérifier si la structure est un vrai tableau de données"""
        if not table or len(table) < 2:
            return False
        
        # Compter les cellules avec des données numériques
        numeric_count = 0
        total_cells = 0
        
        for row in table:
            for cell in row:
                if cell is not None and cell != '':
                    total_cells += 1
                    cell_str = str(cell).strip().replace(' ', '')
                    # Vérifier si c'est un nombre
                    if re.match(r'^-?[\d,\.]+%?$', cell_str):
                        numeric_count += 1
        
        # Un tableau de données devrait avoir au moins 20% de cellules numériques
        if total_cells == 0:
            return False
        
        ratio = numeric_count / total_cells
        return ratio >= 0.15  # Au moins 15% de données numériques
    
    def _has_valid_table_title(self, table: List[List]) -> bool:
        """Vérifier si le tableau commence par un titre valide (Tableau n°X)"""
        if not table or not table[0]:
            return False
        
        first_cell = str(table[0][0] or "").lower()
        # Nettoyer les espaces
        first_cell_cleaned = self._fix_spaced_text(first_cell)
        
        for pattern in self.TABLE_TITLE_PATTERNS:
            if re.search(pattern, first_cell_cleaned):
                return True
        
        return False
    
    def _get_table_quality_score(self, table: List[List]) -> float:
        """Calculer un score de qualité pour le tableau (0 à 1)"""
        if not table or len(table) < 2:
            return 0
        
        score = 0
        
        # 1. Vérifier si le tableau a un titre valide (+0.3)
        if self._has_valid_table_title(table):
            score += 0.3
        
        # 2. Vérifier la cohérence du nombre de colonnes (+0.2)
        col_counts = [len(row) for row in table if row]
        if col_counts:
            most_common_cols = max(set(col_counts), key=col_counts.count)
            consistency = col_counts.count(most_common_cols) / len(col_counts)
            score += 0.2 * consistency
        
        # 3. Vérifier le ratio de données numériques (+0.3)
        numeric_count = 0
        total_cells = 0
        for row in table:
            for cell in row:
                if cell is not None and cell != '':
                    total_cells += 1
                    cell_str = str(cell).strip().replace(' ', '')
                    if re.match(r'^-?[\d,\.]+%?$', cell_str):
                        numeric_count += 1
        
        if total_cells > 0:
            score += 0.3 * (numeric_count / total_cells)
        
        # 4. Vérifier que les cellules ne sont pas trop espacées (+0.2)
        spaced_cells = 0
        for row in table:
            for cell in row:
                if cell and re.search(r'\w\s+\w\s+\w', str(cell)):
                    spaced_cells += 1
        
        if total_cells > 0:
            non_spaced_ratio = 1 - (spaced_cells / total_cells)
            score += 0.2 * non_spaced_ratio
        
        return score
    
    def _extract_tables_from_page(self, page) -> List[Tuple[List[List], Any]]:
        """Extraire les tableaux d'une page avec plusieurs stratégies"""
        tables_with_bbox = []
        
        # Stratégie 1: Utiliser les lignes (bordures)
        try:
            table_finder = page.find_tables(self._table_settings)
            for table in table_finder:
                extracted = table.extract()
                if extracted:
                    tables_with_bbox.append((extracted, table.bbox))
        except Exception:
            pass
        
        # Si pas de tableaux trouvés, essayer la stratégie "text"
        if not tables_with_bbox:
            try:
                text_settings = {
                    "vertical_strategy": "text",
                    "horizontal_strategy": "text",
                    "snap_tolerance": 3,
                }
                tables = page.extract_tables(text_settings)
                for table in tables:
                    if table:
                        tables_with_bbox.append((table, None))
            except Exception:
                pass
        
        return tables_with_bbox
    
    def _detect_table_titles(self, text: str) -> List[Dict[str, Any]]:
        """Détecter tous les titres de tableaux dans le texte"""
        titles = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_lower = line.lower().strip()
            
            for pattern in self.TABLE_TITLE_PATTERNS:
                match = re.search(pattern, line_lower)
                if match:
                    # Capturer le titre complet (peut s'étendre sur plusieurs lignes)
                    full_title = line.strip()
                    
                    # Chercher la suite du titre sur les lignes suivantes
                    j = i + 1
                    while j < len(lines) and j < i + 3:
                        next_line = lines[j].strip()
                        # Si la ligne suivante ne commence pas par un pattern de titre
                        # et n'est pas une unité, c'est peut-être la suite du titre
                        if (not any(re.search(p, next_line.lower()) for p in self.TABLE_TITLE_PATTERNS)
                            and not re.search(r'^\s*\(', next_line)
                            and len(next_line) > 5):
                            # Vérifier si c'est vraiment une continuation
                            if not any(char.isdigit() for char in next_line[:3]):
                                full_title += " " + next_line
                        j += 1
                    
                    # Extraire l'unité si présente
                    unit = self._extract_unit(text, i)
                    
                    titles.append({
                        'title': self._clean_text(full_title),
                        'line_number': i,
                        'unit': unit
                    })
                    break
        
        return titles
    
    def _extract_unit(self, text: str, title_line: int) -> Optional[str]:
        """Extraire l'unité du tableau (ex: En milliards de FCFA)"""
        lines = text.split('\n')
        
        # Chercher dans les lignes proches du titre
        for i in range(title_line, min(title_line + 5, len(lines))):
            line = lines[i]
            for pattern in self.UNIT_PATTERNS:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    return match.group(1) if match.groups() else match.group(0)
        
        return None
    
    def _find_matching_title(self, table: List[List], titles: List[Dict], 
                            table_index: int) -> str:
        """Trouver le titre correspondant au tableau"""
        # Vérifier si le titre est dans la première ligne du tableau
        if table and table[0]:
            first_cell = str(table[0][0] or "").lower()
            for pattern in self.TABLE_TITLE_PATTERNS:
                if re.search(pattern, first_cell):
                    return self._clean_text(str(table[0][0]))
        
        # Sinon, utiliser les titres détectés
        if titles and table_index <= len(titles):
            return titles[table_index - 1]['title']
        
        return f"Tableau {table_index}"
    
    def _process_table(self, raw_table: List[List], page: int, 
                       table_number: int, title: str, 
                       page_text: str) -> Optional[ExtractedTable]:
        """Traiter et nettoyer un tableau brut"""
        if not raw_table or len(raw_table) < 2:
            return None
        
        try:
            # Détecter si le tableau a des cellules fusionnées
            has_merged = self._detect_merged_cells(raw_table)
            
            # Identifier les lignes d'en-tête (peuvent être multiples)
            header_rows, data_start = self._identify_header_rows(raw_table)
            
            # Reconstruire les en-têtes à partir des lignes d'en-tête
            headers = self._reconstruct_headers(raw_table, header_rows)
            
            # Extraire les données (après les en-têtes)
            data_rows = raw_table[data_start:]
            
            # Gérer les cellules fusionnées dans les données
            if has_merged:
                data_rows = self._handle_merged_cells(data_rows, headers)
            
            # Créer le DataFrame
            df = self._create_dataframe(data_rows, headers)
            
            if df is None or df.empty:
                return None
            
            # Identifier le type de tableau
            table_type = self._identify_table_type(df, title)
            
            # Extraire l'unité
            unit = self._extract_unit_from_table(raw_table)
            
            return ExtractedTable(
                title=title,
                page=page,
                table_number=table_number,
                dataframe=df,
                raw_data=raw_table,
                headers=headers,
                table_type=table_type,
                has_merged_cells=has_merged,
                unit=unit
            )
            
        except Exception as e:
            print(f"Erreur lors du traitement du tableau: {e}")
            return None
    
    def _detect_merged_cells(self, table: List[List]) -> bool:
        """Détecter si le tableau contient des cellules fusionnées"""
        for row in table:
            none_count = sum(1 for cell in row if cell is None)
            empty_count = sum(1 for cell in row if cell == '' or cell is None)
            
            # Si plus de 30% des cellules sont vides/None, probablement des fusions
            if len(row) > 0 and empty_count / len(row) > 0.3:
                return True
        
        return False
    
    def _identify_header_rows(self, table: List[List]) -> Tuple[List[int], int]:
        """
        Identifier les lignes d'en-tête du tableau
        Retourne: (indices des lignes d'en-tête, index de début des données)
        """
        header_rows = []
        data_start = 0
        
        for i, row in enumerate(table):
            if i >= 5:  # Maximum 5 lignes d'en-tête
                break
            
            # Vérifier si c'est une ligne de titre
            first_cell = str(row[0] if row else "").lower()
            is_title_row = any(
                re.search(p, first_cell) for p in self.TABLE_TITLE_PATTERNS
            )
            
            # Vérifier si c'est une ligne d'unité
            is_unit_row = bool(re.search(r'^\s*\(.*\)\s*$', first_cell))
            
            # Vérifier si c'est une ligne d'années/périodes
            is_period_row = self._is_period_row(row)
            
            # Vérifier si la ligne contient principalement des nombres (données)
            is_data_row = self._is_data_row(row)
            
            if is_title_row or is_unit_row or is_period_row:
                header_rows.append(i)
                data_start = i + 1
            elif is_data_row and i > 0:
                # On a trouvé la première ligne de données
                break
            else:
                # Ligne ambiguë, vérifier si elle contient des en-têtes
                if self._is_header_row(row):
                    header_rows.append(i)
                    data_start = i + 1
        
        # Si aucune ligne d'en-tête détectée, utiliser la première ligne
        if not header_rows:
            header_rows = [0]
            data_start = 1
        
        return header_rows, data_start
    
    def _is_period_row(self, row: List) -> bool:
        """Vérifier si la ligne contient des périodes (années, trimestres)"""
        text = ' '.join(str(cell) for cell in row if cell)
        
        # Patterns pour les périodes
        period_patterns = [
            r'\b20\d{2}\b',           # Années: 2023, 2024
            r'\bT[1-4]\b',            # Trimestres: T1, T2, T3, T4
            r'\bQ[1-4]\b',            # Quarters: Q1, Q2, Q3, Q4
            r'\b(Jan|Fév|Mar|Avr|Mai|Juin|Juil|Août|Sep|Oct|Nov|Déc)',  # Mois FR
            r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)',     # Mois EN
        ]
        
        matches = sum(1 for p in period_patterns if re.search(p, text, re.IGNORECASE))
        return matches >= 1
    
    def _is_data_row(self, row: List) -> bool:
        """Vérifier si la ligne contient principalement des données numériques"""
        if not row:
            return False
        
        numeric_count = 0
        total_cells = 0
        
        for cell in row:
            if cell is None or cell == '':
                continue
            total_cells += 1
            cell_str = str(cell).strip()
            
            # Vérifier si c'est un nombre (avec séparateurs décimaux/milliers)
            if re.match(r'^-?[\d\s,\.]+%?$', cell_str.replace(' ', '')):
                numeric_count += 1
        
        # Si plus de 50% des cellules non-vides sont numériques
        return total_cells > 0 and numeric_count / total_cells > 0.5
    
    def _is_header_row(self, row: List) -> bool:
        """Vérifier si la ligne ressemble à des en-têtes"""
        if not row:
            return False
        
        text_cells = 0
        numeric_cells = 0
        
        for cell in row:
            if cell is None or cell == '':
                continue
            cell_str = str(cell).strip()
            
            if re.match(r'^-?[\d\s,\.]+%?$', cell_str.replace(' ', '')):
                numeric_cells += 1
            else:
                text_cells += 1
        
        # C'est un en-tête si principalement du texte
        return text_cells > numeric_cells
    
    def _reconstruct_headers(self, table: List[List], header_rows: List[int]) -> List[str]:
        """Reconstruire les en-têtes à partir de plusieurs lignes"""
        if not header_rows:
            return [f"Col_{i}" for i in range(len(table[0]) if table else 0)]
        
        # Nombre de colonnes
        num_cols = max(len(row) for row in table)
        headers = [""] * num_cols
        
        for row_idx in header_rows:
            if row_idx >= len(table):
                continue
            
            row = table[row_idx]
            
            for col_idx, cell in enumerate(row):
                if col_idx >= num_cols:
                    break
                
                if cell is not None and cell != '':
                    cell_text = self._clean_text(str(cell))
                    
                    # Ne pas inclure les titres de tableau ou unités
                    if any(re.search(p, cell_text.lower()) for p in self.TABLE_TITLE_PATTERNS):
                        continue
                    if re.match(r'^\s*\(.*\)\s*$', cell_text):
                        continue
                    
                    # Concaténer avec l'existant
                    if headers[col_idx]:
                        headers[col_idx] += " " + cell_text
                    else:
                        headers[col_idx] = cell_text
        
        # Nettoyer et donner des noms par défaut
        for i, h in enumerate(headers):
            headers[i] = self._clean_text(h) if h else f"Col_{i}"
        
        return headers
    
    def _handle_merged_cells(self, data_rows: List[List], headers: List[str]) -> List[List]:
        """Gérer les cellules fusionnées en propageant les valeurs"""
        processed_rows = []
        num_cols = len(headers)
        
        # Variables pour tracker les valeurs des cellules fusionnées verticalement
        last_values = [None] * num_cols
        
        for row in data_rows:
            # S'assurer que la ligne a le bon nombre de colonnes
            row = list(row) + [None] * (num_cols - len(row)) if len(row) < num_cols else row[:num_cols]
            
            new_row = []
            for col_idx, cell in enumerate(row):
                if cell is None or cell == '':
                    # Propager la valeur précédente si c'est la première colonne
                    # (généralement les labels des lignes)
                    if col_idx == 0 and last_values[col_idx]:
                        new_row.append(last_values[col_idx])
                    else:
                        new_row.append(cell)
                else:
                    clean_cell = self._clean_text(str(cell))
                    new_row.append(clean_cell)
                    last_values[col_idx] = clean_cell
            
            processed_rows.append(new_row)
        
        return processed_rows
    
    def _create_dataframe(self, data_rows: List[List], headers: List[str]) -> Optional[pd.DataFrame]:
        """Créer un DataFrame à partir des données nettoyées"""
        if not data_rows:
            return None
        
        try:
            # S'assurer que toutes les lignes ont le même nombre de colonnes
            num_cols = len(headers)
            normalized_rows = []
            
            for row in data_rows:
                if len(row) < num_cols:
                    row = list(row) + [None] * (num_cols - len(row))
                elif len(row) > num_cols:
                    row = row[:num_cols]
                
                # Nettoyer chaque cellule
                cleaned_row = []
                for cell in row:
                    if cell is None:
                        cleaned_row.append(None)
                    else:
                        cleaned = self._clean_text(str(cell))
                        cleaned_row.append(cleaned if cleaned else None)
                
                normalized_rows.append(cleaned_row)
            
            # Créer le DataFrame
            df = pd.DataFrame(normalized_rows, columns=headers)
            
            # Supprimer les lignes complètement vides
            df = df.dropna(how='all')
            
            # Supprimer les lignes qui sont des sous-titres ou notes
            df = self._filter_data_rows(df)
            
            return df
            
        except Exception as e:
            print(f"Erreur lors de la création du DataFrame: {e}")
            return None
    
    def _filter_data_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """Filtrer les lignes qui ne sont pas des données"""
        if df.empty:
            return df
        
        rows_to_keep = []
        
        for idx, row in df.iterrows():
            # Vérifier si la ligne contient au moins une valeur numérique
            has_numeric = False
            for val in row:
                if val is not None and val != '':
                    val_str = str(val).strip()
                    if re.match(r'^-?[\d\s,\.]+%?$', val_str.replace(' ', '')):
                        has_numeric = True
                        break
            
            # Vérifier si c'est une ligne de source ou note
            first_val = str(row.iloc[0] or "").lower()
            is_note = any(kw in first_val for kw in ['source', 'note', 'nota', '(*)', '**'])
            
            if has_numeric and not is_note:
                rows_to_keep.append(idx)
        
        return df.loc[rows_to_keep].reset_index(drop=True)
    
    def _identify_table_type(self, df: pd.DataFrame, title: str) -> TableType:
        """Identifier le type de tableau basé sur le titre et les colonnes"""
        if df is None or df.empty:
            return TableType.UNKNOWN
        
        # Combiner titre et colonnes pour l'analyse
        text_to_analyze = title.lower() + ' ' + ' '.join([str(col).lower() for col in df.columns])
        
        # Vérifier aussi la première colonne (souvent des labels)
        if len(df.columns) > 0:
            first_col_text = ' '.join(str(v).lower() for v in df.iloc[:, 0] if v)
            text_to_analyze += ' ' + first_col_text
        
        # Patterns pour identifier les types
        type_patterns = {
            TableType.LOANS: ['prêt', 'loan', 'créancier', 'emprunt', 'crédit'],
            TableType.SCHEDULE: ['échéancier', 'échéance', 'schedule', 'remboursement'],
            TableType.PAYMENTS: ['règlement', 'paiement', 'payment', 'règlements'],
            TableType.DEBT_STOCK: ['encours', 'stock', 'dette', 'debt', 'outstanding'],
            TableType.SERVICE: ['service', 'debt service', 'service de la dette'],
            TableType.CREDITORS: ['créancier', 'creditor', 'prêteur', 'bailleur'],
            TableType.INDICATORS: ['indicateur', 'indicator', 'ratio', 'taux', 'coût', 'risque']
        }
        
        max_score = 0
        detected_type = TableType.UNKNOWN
        
        for table_type, keywords in type_patterns.items():
            score = sum(2 if kw in text_to_analyze else 0 for kw in keywords)
            if score > max_score:
                max_score = score
                detected_type = table_type
        
        return detected_type if max_score > 0 else TableType.UNKNOWN
    
    def _extract_unit_from_table(self, table: List[List]) -> Optional[str]:
        """Extraire l'unité à partir des premières lignes du tableau"""
        for row in table[:3]:  # Vérifier les 3 premières lignes
            for cell in row:
                if cell:
                    cell_str = str(cell)
                    for pattern in self.UNIT_PATTERNS:
                        match = re.search(pattern, cell_str, re.IGNORECASE)
                        if match:
                            return match.group(1) if match.groups() else match.group(0)
        return None
    
    def _fix_spaced_text(self, text: str) -> str:
        """Corriger les textes avec espaces entre les lettres (T a b l e a u -> Tableau)"""
        if not text:
            return text
        
        result = text
        
        # Appliquer les corrections pour les mots connus
        for word, pattern in self.SPACED_TEXT_PATTERNS.items():
            result = re.sub(pattern, word, result, flags=re.IGNORECASE)
        
        # Corriger aussi les nombres espacés (1 000,0 -> reste tel quel, c'est le séparateur de milliers)
        # Mais corriger les années espacées (2 0 2 3 -> 2023)
        result = re.sub(r'(\d)\s+(\d)\s+(\d)\s+(\d)(?!\d)', r'\1\2\3\4', result)
        
        # Corriger T1, T2, T3, T4 espacés
        result = re.sub(r'T\s+(\d)', r'T\1', result, flags=re.IGNORECASE)
        
        return result
    
    def _clean_text(self, text: str) -> str:
        """Nettoyer le texte extrait"""
        if not text or text == 'None':
            return ''
        
        # Remplacer les retours à la ligne par des espaces
        text = text.replace('\n', ' ')
        
        # Corriger les textes espacés
        text = self._fix_spaced_text(text)
        
        # Supprimer les espaces multiples
        text = re.sub(r'\s+', ' ', text)
        
        # Supprimer les espaces en début et fin
        text = text.strip()
        
        return text
    
    def suggest_table_mapping(self, df: pd.DataFrame, table_type: TableType = None) -> Dict[str, Any]:
        """Suggérer un mapping vers les tables de la base de données"""
        if table_type is None:
            table_type = self._identify_table_type(df, "")
        
        mappings = {
            TableType.LOANS: {
                'target_table': 'loans',
                'suggested_columns': {
                    'loan_reference': ['référence', 'reference', 'ref', 'code'],
                    'principal_amount': ['montant', 'amount', 'principal'],
                    'currency_code': ['devise', 'currency', 'monnaie'],
                    'interest_rate': ['taux', 'rate', 'intérêt'],
                    'contract_date': ['date', 'date contrat', 'contract date']
                }
            },
            TableType.SCHEDULE: {
                'target_table': 'payment_schedule',
                'suggested_columns': {
                    'due_date': ['date', 'échéance', 'due date'],
                    'principal_due': ['principal', 'capital'],
                    'interest_due': ['intérêt', 'interest', 'intérêts']
                }
            },
            TableType.DEBT_STOCK: {
                'target_table': 'loans',
                'suggested_columns': {
                    'principal_amount': ['encours', 'stock', 'montant', 'amount']
                }
            },
            TableType.PAYMENTS: {
                'target_table': 'payments',
                'suggested_columns': {
                    'amount': ['montant', 'règlement', 'payment'],
                    'principal': ['principal', 'capital'],
                    'interest': ['intérêt', 'interest']
                }
            },
            TableType.INDICATORS: {
                'target_table': 'indicators',
                'suggested_columns': {
                    'indicator_name': ['indicateur', 'ratio'],
                    'value': ['valeur', 'value', '%']
                }
            }
        }
        
        return {
            'table_type': table_type.value if isinstance(table_type, TableType) else table_type,
            'target_table': mappings.get(table_type, {}).get('target_table', 'unknown'),
            'suggested_mappings': mappings.get(table_type, {}).get('suggested_columns', {}),
            'confidence': 'high' if table_type in mappings else 'low'
        }
    
    # Garder la compatibilité avec l'ancienne interface
    def identify_table_type(self, df: pd.DataFrame) -> str:
        """Identifier le type de tableau (compatibilité)"""
        table_type = self._identify_table_type(df, "")
        return table_type.value


def extract_pdf_to_excel(pdf_path: str, output_dir: str = "output") -> List[str]:
    """Extraire les tableaux d'un PDF et les sauvegarder en fichiers Excel"""
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()
    
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)
    
    excel_files = []
    pdf_name = Path(pdf_path).stem
    
    for i, table_info in enumerate(result['tables'], 1):
        df = table_info['dataframe']
        title_slug = re.sub(r'[^\w\s-]', '', table_info.get('title', ''))[:30]
        filename = f"{pdf_name}_table_{i}_page_{table_info['page']}_{title_slug}.xlsx"
        filepath = output_path / filename
        
        df.to_excel(filepath, index=False)
        excel_files.append(str(filepath))
        print(f"✓ Tableau {i} exporté: {filename}")
    
    return excel_files


if __name__ == "__main__":
    # Test du module amélioré
    pdf_path = "/home/alannmatis/Sample_Dette.pdf"
    
    print("=" * 60)
    print("TEST DE L'EXTRACTEUR PDF AMÉLIORÉ")
    print("=" * 60)
    
    extractor = PDFExtractor(pdf_path)
    result = extractor.extract_all()
    
    print(f"\nFichier: {result['filename']}")
    print(f"Pages: {result['metadata']['total_pages']}")
    print(f"Tableaux trouvés: {len(result['tables'])}")
    
    for table_info in result['tables']:
        print(f"\n{'='*50}")
        print(f"📊 {table_info['title']}")
        print(f"   Page: {table_info['page']}")
        print(f"   Type: {table_info['table_type']}")
        print(f"   Dimensions: {table_info['rows']} x {table_info['columns']}")
        print(f"   Cellules fusionnées: {'Oui' if table_info['has_merged_cells'] else 'Non'}")
        print(f"   Unité: {table_info.get('unit', 'Non détectée')}")
        print(f"   En-têtes: {table_info['headers'][:5]}...")
        
        df = table_info['dataframe']
        print(f"\n   Aperçu des données:")
        print(df.head(3).to_string(index=False))
