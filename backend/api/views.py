import io, uuid, json, math
from pathlib import Path
import numpy as np
import pandas as pd
from django.conf import settings
from django.http import HttpResponse
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status


def clean_value(value):
    if value is None or (isinstance(value, float) and (math.isnan(value) or math.isinf(value))): return None
    if isinstance(value, (np.integer,)): return int(value)
    if isinstance(value, (np.floating,)): return float(value) if np.isfinite(value) else None
    if isinstance(value, (pd.Timestamp,)): return value.isoformat()
    if pd.isna(value): return None
    if isinstance(value, (np.bool_,)): return bool(value)
    return value.item() if hasattr(value, 'item') else value


def records(df):
    return [{str(k): clean_value(v) for k, v in row.items()} for row in df.to_dict(orient='records')]


def get_path(dataset_id):
    # UUID-only IDs prevent path traversal.
    try: safe_id = str(uuid.UUID(dataset_id))
    except Exception: return None
    return Path(settings.MEDIA_ROOT) / f'{safe_id}.csv'


def read_df(dataset_id):
    path = get_path(dataset_id)
    if not path or not path.exists(): return None
    try: return pd.read_csv(path, low_memory=False)
    except UnicodeDecodeError: return pd.read_csv(path, encoding='latin-1', low_memory=False)


def numeric_col(df, options):
    for name in options:
        if name in df.columns and pd.api.types.is_numeric_dtype(df[name]): return name
    for name in options:
        if name in df.columns:
            converted = pd.to_numeric(df[name], errors='coerce')
            if converted.notna().any():
                df[name] = converted
                return name
    return None


def first_col(df, names):
    lower = {str(c).lower(): c for c in df.columns}
    for n in names:
        if n.lower() in lower: return lower[n.lower()]
    return None


@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def upload_csv(request):
    uploaded = request.FILES.get('file')
    if not uploaded: return Response({'error': 'Please choose a CSV file.'}, status=400)
    if not uploaded.name.lower().endswith('.csv'): return Response({'error': 'Only CSV files are supported.'}, status=400)
    if uploaded.size > 25 * 1024 * 1024: return Response({'error': 'Maximum upload size is 25 MB.'}, status=400)
    try:
        raw = uploaded.read()
        try: df = pd.read_csv(io.BytesIO(raw), low_memory=False)
        except UnicodeDecodeError: df = pd.read_csv(io.BytesIO(raw), encoding='latin-1', low_memory=False)
        if len(df.columns) == 0: raise ValueError('The CSV has no columns.')
        if len(df) > 250000: raise ValueError('Maximum supported dataset size is 250,000 rows.')
    except Exception as exc: return Response({'error': f'Could not read CSV: {exc}'}, status=400)
    dataset_id = str(uuid.uuid4())
    settings.MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
    # Preserve original upload. Processing happens on a separate working copy.
    (settings.MEDIA_ROOT / f'{dataset_id}.csv').write_bytes(raw)
    return Response({'dataset_id': dataset_id, 'filename': uploaded.name, 'rows': int(df.shape[0]), 'columns': int(df.shape[1]), 'column_names': [str(c) for c in df.columns], 'preview': records(df.head(5)), 'dtypes': {str(k): str(v) for k,v in df.dtypes.items()}}, status=201)


@api_view(['POST'])
def apply_pandas(request, dataset_id):
    df = read_df(dataset_id)
    if df is None: return Response({'error': 'Dataset not found. Please upload it again.'}, status=404)
    original_rows, original_cols = df.shape
    report = []
    def log(name, description, result=None, state='applied'):
        item = {'query': name, 'description': description, 'status': state}
        if result is not None: item['result'] = result
        report.append(item)
    # 1. Inspect dataset: head, tail, sample, shape, columns, info, describe, value_counts.
    log('head()', 'First five rows.', records(df.head(5)))
    log('tail()', 'Last five rows.', records(df.tail(5)))
    log('sample()', 'Five random rows (or fewer for small datasets).', records(df.sample(min(5, len(df)), random_state=42)) if len(df) else [])
    log('shape', 'Dataset dimensions.', {'rows': int(df.shape[0]), 'columns': int(df.shape[1])})
    log('columns', 'All column names.', [str(c) for c in df.columns])
    info = [{'column': str(c), 'dtype': str(df[c].dtype), 'non_null': int(df[c].count()), 'null': int(df[c].isna().sum())} for c in df.columns]
    log('info()', 'Column names, data types and non-empty values.', info)
    try: desc = df.describe(include='all').replace({np.nan: None}).to_dict()
    except Exception: desc = {}
    log('describe()', 'Descriptive statistics for available columns.', {str(k): {str(a): clean_value(b) for a,b in v.items()} for k,v in desc.items()})
    region = first_col(df, ['Region'])
    if region: log('value_counts()', f'Frequency counts for {region}.', {str(k): int(v) for k,v in df[region].value_counts(dropna=False).items()})
    else: log('value_counts()', 'Region column not found; frequency counts skipped.', state='skipped')
    # 2. Data quality and cleaning.
    missing = {str(k): int(v) for k,v in df.isna().sum().items()}
    log('isnull().sum()', 'Missing values in every column.', missing)
    duplicate_count = int(df.duplicated().sum())
    log('duplicated().sum()', 'Number of exact duplicate rows.', duplicate_count)
    df = df.drop_duplicates().copy()
    log('drop_duplicates()', 'Removed exact duplicate rows.', {'removed': duplicate_count})
    postal = first_col(df, ['Postal Code', 'PostalCode', 'Zip Code'])
    if postal:
        missing_postal = int(df[postal].isna().sum())
        df[postal] = df[postal].fillna('Unknown').astype('string')
        log('fillna()', f'Filled missing {postal} values with Unknown.', {'filled': missing_postal})
    else: log('fillna()', 'Postal Code column not found; no placeholder was inserted.', state='skipped')
    # The guide describes dropna as optional; report its impact without deleting useful records.
    log('dropna()', 'Optional operation evaluated; rows with missing values are retained to avoid unintended data loss.', {'rows_with_missing': int(df.isna().any(axis=1).sum()), 'rows_retained': int(len(df))}, 'review')
    if postal:
        log('astype()', f'Converted {postal} to string safely.', str(df[postal].dtype))
    else: log('astype()', 'Postal Code column not found; conversion skipped.', state='skipped')
    sales = first_col(df, ['Sales', 'Total Sales'])
    if sales == 'Sales':
        df = df.rename(columns={'Sales': 'Total Sales'}); sales = 'Total Sales'
        log('rename()', 'Renamed Sales to Total Sales.', {'Sales': 'Total Sales'})
    elif sales: log('rename()', 'Sales column already uses the Total Sales name or alternate schema.', state='review')
    else: log('rename()', 'Sales column not found; rename skipped.', state='skipped')
    date_col = first_col(df, ['Order Date', 'Date', 'OrderDate'])
    if date_col:
        converted = pd.to_datetime(df[date_col], errors='coerce')
        valid = int(converted.notna().sum())
        df[date_col] = converted
        log('to_datetime()', f'Converted {date_col} to datetime; invalid or blank dates become missing.', {'valid_dates': valid, 'invalid_or_missing': int(converted.isna().sum())})
    else: log('to_datetime()', 'No recognized order date column; conversion skipped.', state='skipped')
    # 3. Selection, filters and sorting: apply all examples where relevant and keep full dataset for exploration.
    order_id = first_col(df, ['Order ID']); customer = first_col(df, ['Customer Name'])
    if sales:
        log("df['Sales']", f'Single-column selection (using {sales}).', {'column': sales, 'sample': [clean_value(x) for x in df[sales].head(5)]})
        selected = [c for c in [order_id, customer, sales] if c]
        log('multiple columns', 'Select Order ID, Customer Name and Sales where available.', {'columns': [str(c) for c in selected]})
    else:
        log('column selection', 'No sales column available; selection example skipped.', state='skipped')
    if region:
        west = df[df[region].astype(str).str.casefold() == 'west']
        log('loc[]', 'Rows for West region.', {'matching_rows': int(len(west)), 'preview': records(west.head(5))})
        east_west = df[df[region].astype(str).str.casefold().isin(['east','west'])]
        log('isin()', 'Rows where Region is East or West.', {'matching_rows': int(len(east_west)), 'preview': records(east_west.head(5))})
    else:
        log('loc[]', 'Region column not found.', state='skipped'); log('isin()', 'Region column not found.', state='skipped')
    log('iloc[]', 'First five rows and first three columns.', records(df.iloc[:5, :3]))
    if sales:
        sales_num = pd.to_numeric(df[sales], errors='coerce')
        over = df[sales_num > 500]
        log('filter condition', 'Rows where Sales is greater than 500.', {'matching_rows': int(len(over)), 'preview': records(over.head(5))})
        if region:
            mask = (df[region].astype(str).str.casefold() == 'west') & (sales_num > 500)
            both = df[mask]
            log('two conditions', 'West region and Sales greater than 500.', {'matching_rows': int(len(both)), 'preview': records(both.head(5))})
        else: log('two conditions', 'Region column not found; combined filter skipped.', state='skipped')
        log('sort_values()', 'Rows sorted from highest to lowest sales.', records(df.sort_values(sales, ascending=False, na_position='last').head(5)))
    else:
        for q in ['filter condition','two conditions','sort_values()']: log(q, 'Sales column not found; operation skipped.', state='skipped')
    # 4. Calculations and groupings.
    if sales:
        s = pd.to_numeric(df[sales], errors='coerce')
        log('sum()', 'Sum of Sales.', clean_value(s.sum()))
        log('mean()', 'Average Sales.', clean_value(s.mean()))
        log('max() and min()', 'Highest and lowest Sales.', {'max': clean_value(s.max()), 'min': clean_value(s.min())})
    else:
        for q in ['sum()','mean()','max() and min()']: log(q, 'Sales column not found.', state='skipped')
    order_col = first_col(df, ['Order ID'])
    if order_col: log('count()', 'Non-empty Order ID values.', int(df[order_col].count()))
    else: log('count()', 'Order ID not found; counted non-empty rows instead.', int(df.count().sum()), 'review')
    if region and sales:
        grouped = df.assign(_sales=pd.to_numeric(df[sales], errors='coerce')).groupby(region, dropna=False)['_sales'].sum()
        log('groupby()', 'Total Sales by Region.', {str(k): clean_value(v) for k,v in grouped.items()})
    else: log('groupby()', 'Region or Sales column missing; grouping skipped.', state='skipped')
    category = first_col(df, ['Category'])
    if category and sales:
        grouped = df.assign(_sales=pd.to_numeric(df[sales], errors='coerce')).groupby(category, dropna=False)['_sales'].agg(['sum','mean'])
        log('agg()', 'Total and average Sales by Category.', {str(k): {'sum': clean_value(v['sum']), 'mean': clean_value(v['mean'])} for k,v in grouped.iterrows()})
    else: log('agg()', 'Category or Sales column missing; aggregation skipped.', state='skipped')
    # Persist cleaned copy separately; original uploaded CSV remains unchanged.
    clean_path = Path(settings.MEDIA_ROOT) / f'{dataset_id}_cleaned.csv'
    df.to_csv(clean_path, index=False)
    return Response({'dataset_id': dataset_id, 'original_rows': original_rows, 'original_columns': original_cols, 'cleaned_rows': int(df.shape[0]), 'cleaned_columns': int(df.shape[1]), 'columns': [str(c) for c in df.columns], 'preview': records(df.head(5)), 'report': report, 'cleaned_file': f'/api/{dataset_id}/export/'})


def filtered_df(df, params):
    q = (params.get('q') or '').strip().lower()
    if q:
        mask = df.astype('string').apply(lambda col: col.str.contains(q, case=False, na=False, regex=False)).any(axis=1)
        df = df[mask]
    for key, candidates in [('region', ['Region']), ('category', ['Category'])]:
        value = params.get(key)
        col = first_col(df, candidates)
        if value and value != 'All' and col:
            df = df[df[col].astype(str).str.casefold() == value.casefold()]
    return df


@api_view(['GET'])
def dataset_rows(request, dataset_id):
    df = read_df(dataset_id)
    if df is None: return Response({'error': 'Dataset not found.'}, status=404)
    clean_path = Path(settings.MEDIA_ROOT) / f'{dataset_id}_cleaned.csv'
    if clean_path.exists():
        try: df = pd.read_csv(clean_path, low_memory=False)
        except Exception: pass
    df = filtered_df(df, request.query_params)
    total = len(df)
    try: page = max(1, int(request.query_params.get('page', 1)))
    except ValueError: page = 1
    try: page_size = min(100, max(1, int(request.query_params.get('page_size', 25))))
    except ValueError: page_size = 25
    start = (page - 1) * page_size
    return Response({'rows': records(df.iloc[start:start+page_size]), 'total': total, 'page': page, 'page_size': page_size, 'pages': max(1, math.ceil(total/page_size)), 'columns': [str(c) for c in df.columns], 'regions': sorted([str(x) for x in df[first_col(df,['Region'])].dropna().unique()]) if first_col(df,['Region']) else [], 'categories': sorted([str(x) for x in df[first_col(df,['Category'])].dropna().unique()]) if first_col(df,['Category']) else []})


@api_view(['GET'])
def dashboard(request, dataset_id):
    df = read_df(dataset_id)
    if df is None: return Response({'error': 'Dataset not found.'}, status=404)
    clean_path = Path(settings.MEDIA_ROOT) / f'{dataset_id}_cleaned.csv'
    if clean_path.exists():
        try: df = pd.read_csv(clean_path, low_memory=False)
        except Exception: pass
    df = filtered_df(df, request.query_params)
    sales = first_col(df, ['Total Sales','Sales']); profit = first_col(df, ['Profit']); order = first_col(df, ['Order ID']); region = first_col(df,['Region']); category = first_col(df,['Category']); subcat = first_col(df,['Sub-Category']); date = first_col(df,['Order Date','Date','OrderDate'])
    def total(col): return clean_value(pd.to_numeric(df[col], errors='coerce').sum()) if col else 0
    def grouped(col, metric):
        if not col or not metric: return []
        temp = df[[col,metric]].copy(); temp[metric] = pd.to_numeric(temp[metric], errors='coerce')
        out = temp.groupby(col, dropna=False)[metric].sum().sort_values(ascending=False).head(15)
        return [{'name': str(k) if pd.notna(k) else 'Unknown', 'value': clean_value(v)} for k,v in out.items()]
    monthly=[]
    if date and sales:
        dates = pd.to_datetime(df[date], errors='coerce'); values = pd.to_numeric(df[sales], errors='coerce')
        temp = pd.DataFrame({'month': dates.dt.to_period('M').astype(str), 'value': values}).dropna()
        monthly = [{'month': str(k), 'sales': clean_value(v)} for k,v in temp.groupby('month')['value'].sum().sort_index().items()]
    return Response({'kpis': {'total_sales': total(sales), 'total_profit': total(profit), 'total_orders': int(df[order].nunique()) if order else int(len(df)), 'records': int(len(df)), 'average_order_value': clean_value(pd.to_numeric(df[sales], errors='coerce').mean()) if sales else 0}, 'sales_by_region': grouped(region,sales), 'sales_by_category': grouped(category,sales), 'profit_by_subcategory': grouped(subcat,profit), 'monthly_sales': monthly, 'columns': [str(c) for c in df.columns], 'filters': {'regions': sorted([str(x) for x in df[region].dropna().unique()]) if region else [], 'categories': sorted([str(x) for x in df[category].dropna().unique()]) if category else []}})


@api_view(['GET'])
def export_csv(request, dataset_id):
    df = read_df(dataset_id)
    if df is None: return Response({'error': 'Dataset not found.'}, status=404)
    clean_path = Path(settings.MEDIA_ROOT) / f'{dataset_id}_cleaned.csv'
    if clean_path.exists(): df = pd.read_csv(clean_path, low_memory=False)
    df = filtered_df(df, request.query_params)
    response = HttpResponse(df.to_csv(index=False), content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="mikora_cleaned_{dataset_id[:8]}.csv"'
    return response
