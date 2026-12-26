import argparse,json
def calculate(sales_cents,returns_cents):
    if any(type(n) is not int or n<0 for n in (sales_cents,returns_cents)):
        raise ValueError('输入必须是非负整数分')
    return {'net_cents':sales_cents-returns_cents}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sales-cents',type=int,required=True);p.add_argument('--returns-cents',type=int,required=True);a=p.parse_args()
    try:print(json.dumps(calculate(a.sales_cents,a.returns_cents)))
    except ValueError as e:p.error(str(e))
