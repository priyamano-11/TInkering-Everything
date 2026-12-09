"""Refresh Costco annual data; run with python3 fetch_costco.py."""
import json
import os
from datetime import date
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET
from decimal import Decimal

URL = 'https://data.sec.gov/api/xbrl/companyfacts/CIK0000909832.json'
NS = {'x': 'http://www.xbrl.org/2003/instance',
      'd': 'http://xbrl.org/2006/xbrldi'}
REVENUE = 'RevenueFromContractWithCustomerExcludingAssessedTax'


def download(url, email):
    request = Request(url, headers={'User-Agent': f'Tinkering Everything {email}'})
    with urlopen(request, timeout=45) as response:
        return response.read()


def annual_records(facts, tag):
    return [r for r in facts[tag]['units']['USD']
            if r.get('form') == '10-K' and r.get('start')
            and 350 <= (date.fromisoformat(r['end']) - date.fromisoformat(r['start'])).days <= 380]


def same_period(facts, tag, reference):
    values = {r['val'] for r in annual_records(facts, tag)
              if all(r.get(k) == reference.get(k) for k in ('start', 'end', 'accn'))}
    if len(values) != 1:
        raise ValueError(f'Missing or ambiguous {tag} in matching filing')
    return values.pop()


def revenue_split(xml, start, end, total):
    root = ET.fromstring(xml)
    # Identify consolidated product and membership contexts, not geographic segments.
    contexts = {}
    for c in root.findall('x:context', NS):
        if (c.findtext('x:period/x:startDate', namespaces=NS) != start or
                c.findtext('x:period/x:endDate', namespaces=NS) != end):
            continue
        if c.findall('.//d:typedMember', NS):
            continue
        members = c.findall('.//d:explicitMember', NS)
        if len(members) == 1:
            name = (members[0].text or '').strip().split(':')[-1]
            if name in ('ProductMember', 'MembershipMember'):
                contexts[c.attrib['id']] = name
    usd_units = {u.attrib['id'] for u in root.findall('x:unit', NS)
                 if len(u) == 1 and (u.findtext('x:measure', default='', namespaces=NS).split(':')[-1] == 'USD')}
    values = {'ProductMember': set(), 'MembershipMember': set()}
    for fact in root:
        if fact.tag.split('}')[-1] != REVENUE or not fact.tag.startswith('{http://fasb.org/us-gaap/'):
            continue
        member = contexts.get(fact.get('contextRef'))
        if member and fact.get('unitRef') in usd_units and fact.text:
            values[member].add(int(Decimal(fact.text.strip())))
    if any(len(v) != 1 for v in values.values()):
        raise ValueError('Net sales or membership fees could not be uniquely identified; no file changed.')
    sales = values['ProductMember'].pop()
    fees = values['MembershipMember'].pop()
    if sales <= 0 or fees < 0 or abs(sales + fees - total) > 1_000_000:
        raise ValueError('Revenue reconciliation failed; no file changed.')
    return sales, fees


def main():
    email = os.environ.get('SEC_CONTACT_EMAIL') or input('Enter your contact email: ').strip()
    if not email or '@' not in email:
        raise ValueError('A contact email is required for SEC requests.')
    print('Retrieving Costco annual financial data...')
    facts = json.loads(download(URL, email))['facts']['us-gaap']
    profit = max(annual_records(facts, 'OperatingIncomeLoss'), key=lambda r: (r['end'], r['filed']))
    total = same_period(facts, REVENUE, profit)
    # Costco's annual reports use cost-YYYYMMDD.htm. Obtain the extracted XBRL instance.
    base = 'https://www.sec.gov/Archives/edgar/data/909832/' + profit['accn'].replace('-', '') + '/'
    stem = 'cost-' + profit['end'].replace('-', '')
    xml_url = base + stem + '_htm.xml'
    sales, fees = revenue_split(download(xml_url, email), profit['start'], profit['end'], total)
    income = profit['val']
    result = {
        'company': 'Costco Wholesale Corporation', 'ticker': 'COST', 'currency': 'USD',
        'period_end': profit['end'], 'filing_date': profit['filed'], 'accession_number': profit['accn'],
        'total_revenue': total, 'net_sales': sales, 'membership_fees': fees,
        'operating_income': income, 'operating_margin_percent': round(100 * income / total, 2),
        'break_even_discount_percent': round(100 * income / sales, 4),
        'source': URL, 'filing_url': base + stem + '.htm', 'xbrl_source': xml_url
    }
    output = Path(__file__).parent / 'costco-data.json'
    temp = output.with_suffix('.tmp')
    temp.write_text(json.dumps(result, indent=4) + '\n', encoding='utf-8')
    temp.replace(output)
    print(f"Fiscal year ended: {profit['end']}")
    print(f'Total revenue: ${total / 1e9:.3f} billion')
    print(f'Net sales: ${sales / 1e9:.3f} billion')
    print(f'Membership fees: ${fees / 1e9:.3f} billion')
    print(f'Operating income: ${income / 1e9:.3f} billion')
    print(f"Break-even discount: {result['break_even_discount_percent']:.2f}%")
    print('Success! costco-data.json updated.')


if __name__ == '__main__':
    main()
