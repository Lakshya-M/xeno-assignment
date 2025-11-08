import pandas as pd
import numpy as np
import re
from pathlib import Path
from datetime import datetime

synonyms = {
    'customer_id': ['customer id','cust id','id','customerid','cid'],
    'full_name': ['full name','name','customer name','fullname'],
    'email': ['email','mail','email id','emailid','e-mail'],
    'phone': ['phone','mobile','phone number','mobile number','contact','contact number'],
    'city': ['city','location','town'],
    'signup_date': ['signup date','sign up date','registered on','registration date','created at','created on','joined on','signup_date','date']
}

def prompt_path():
    p = Path('data/raw/customers_raw.xlsx')
    if p.exists():
        return p
    s = input('Enter path to input file (.xlsx or .csv): ').strip()
    return Path(s)

def load_df(path):
    if path.suffix.lower() == '.csv':
        return pd.read_csv(path)
    return pd.read_excel(path)

def normalize_cols(cols):
    base = []
    for c in cols:
        x = re.sub(r'[^a-z0-9]+',' ',str(c).lower()).strip()
        base.append(x)
    return base

def guess_mapping(df):
    norm = normalize_cols(df.columns)
    mapping = {}
    for target, alts in synonyms.items():
        idx = None
        for i, n in enumerate(norm):
            if n in alts:
                idx = i
                break
        if idx is not None:
            mapping[target] = df.columns[idx]
    return mapping

def ask_mapping(df, auto):
    print('Columns in file:')
    for i, c in enumerate(df.columns):
        print(f'{i+1}. {c}')
    mapping = {}
    for key in ['customer_id','full_name','email','phone','city','signup_date']:
        if key in auto:
            use = input(f'{key} -> detected \"{auto[key]}\". Press Enter to accept or type column name: ').strip()
            mapping[key] = auto[key] if use=='' else use
        else:
            val = input(f'Enter column name for {key}: ').strip()
            mapping[key] = val
    return mapping

def coerce_dates(s):
    x = pd.to_datetime(s, errors='coerce', dayfirst=True, infer_datetime_format=True)
    y = pd.to_datetime(s, errors='coerce', dayfirst=False, infer_datetime_format=True)
    out = x.fillna(y)
    return out.dt.date

def is_valid_email(e):
    if not isinstance(e,str):
        return False
    e = e.strip()
    return re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", e) is not None

def is_valid_phone(p):
    if not isinstance(p,str) and not isinstance(p,int) and not isinstance(p,float):
        return False
    s = str(p).strip()
    if s.startswith("+") or ' ' in s or '-' in s or '(' in s or ')' in s:
        return False
    if not s.isdigit():
        return False
    return len(s)==10

def yesno(msg):
    ans = input(msg+" (Y/n): ").strip().lower()
    if ans in ['', 'y', 'yes']:
        return True
    if ans in ['n','no']:
        return False
    return True

path = prompt_path()
df_raw = load_df(path)

for c in df_raw.columns:
    if df_raw[c].dtype==object:
        df_raw[c] = df_raw[c].astype(str).str.strip()

auto = guess_mapping(df_raw)
map_cols = ask_mapping(df_raw, auto)

missing = [k for k in map_cols if map_cols[k] not in df_raw.columns]
if missing:
    raise SystemExit(f'Missing columns: {missing}')

df = df_raw.rename(columns={map_cols['customer_id']:'customer_id', map_cols['full_name']:'full_name', map_cols['email']:'email', map_cols['phone']:'phone', map_cols['city']:'city', map_cols['signup_date']:'signup_date'})[['customer_id','full_name','email','phone','city','signup_date']].copy()

df['email'] = df['email'].astype(str).str.lower().str.strip()
df['city'] = df['city'].astype(str).str.title().str.strip()
df['full_name'] = df['full_name'].astype(str).str.strip()

parsed_dates = coerce_dates(df['signup_date'])
invalid_date_mask = parsed_dates.isna()
df['signup_date'] = parsed_dates.astype('string')

invalid_email_mask = ~df['email'].apply(is_valid_email)
invalid_phone_mask = ~df['phone'].apply(is_valid_phone)
blank_email_mask = df['email'].isna() | (df['email'].astype(str).str.len()==0) | (df['email'].astype(str).str.lower().isin(['nan','none']))
blank_phone_mask = df['phone'].isna() | (df['phone'].astype(str).str.len()==0) | (df['phone'].astype(str).str.lower().isin(['nan','none']))
dup_mask = df.duplicated(subset=['customer_id'], keep='first')

counts = {
    'invalid_email': int(invalid_email_mask.sum()),
    'invalid_phone': int(invalid_phone_mask.sum()),
    'missing_email': int(blank_email_mask.sum()),
    'missing_phone': int(blank_phone_mask.sum()),
    'invalid_date': int(invalid_date_mask.sum()),
    'duplicate_customer_id': int(dup_mask.sum())
}

invalid = []

def collect(mask, reason):
    if mask.any():
        tmp = df.loc[mask].copy()
        tmp['invalid_reason'] = reason
        invalid.append(tmp)

if counts['invalid_email']>0:
    print(f'invalid emails: {counts["invalid_email"]}')
    if yesno('Drop rows with invalid emails?'):
        collect(invalid_email_mask,'invalid_email')
        df = df.loc[~invalid_email_mask]

if counts['invalid_phone']>0:
    print(f'invalid phones: {counts["invalid_phone"]}')
    if yesno('Drop rows with invalid phones?'):
        collect(invalid_phone_mask,'invalid_phone')
        df = df.loc[~invalid_phone_mask]

if counts['missing_email']>0:
    print(f'missing emails: {counts["missing_email"]}')
    if yesno('Drop rows with missing emails?'):
        collect(blank_email_mask,'missing_email')
        df = df.loc[~blank_email_mask]

if counts['missing_phone']>0:
    print(f'missing phones: {counts["missing_phone"]}')
    if yesno('Drop rows with missing phones?'):
        collect(blank_phone_mask,'missing_phone')
        df = df.loc[~blank_phone_mask]

if counts['invalid_date']>0:
    print(f'unparseable dates: {counts["invalid_date"]}')
    if yesno('Drop rows with unparseable dates?'):
        collect(invalid_date_mask,'invalid_date')
        df = df.loc[~invalid_date_mask]

if counts['duplicate_customer_id']>0:
    print(f'duplicate customer_id rows (keeping first): {counts["duplicate_customer_id"]}')
    if yesno('Drop duplicate customer_id rows beyond first occurrence?'):
        collect(dup_mask,'duplicate_customer_id')
        df = df.loc[~dup_mask]

out_dir = Path('data/staging')
out_dir.mkdir(parents=True, exist_ok=True)

valid_path = out_dir/'staging_valid.csv'
invalid_path = out_dir/'invalid_rows.csv'

df.to_csv(valid_path, index=False)

if invalid:
    pd.concat(invalid, ignore_index=True).to_csv(invalid_path, index=False)
else:
    pd.DataFrame(columns=list(df.columns)+['invalid_reason']).to_csv(invalid_path, index=False)

print('----------------------------------------------')
print('Summary before drops:')
for k,v in counts.items():
    print(f'{k}: {v}')
print('----------------------------------------------')
print('Saved:', valid_path.as_posix())
print('Saved:', invalid_path.as_posix())
