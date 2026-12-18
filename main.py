import argparse
from forgeai.factory import run_factory
def main():
    p=argparse.ArgumentParser(description='ForgeAI grounded agent factory'); sub=p.add_subparsers(dest='cmd',required=True); f=sub.add_parser('factory'); f.add_argument('--brief',required=True); f.add_argument('--docs',required=True); f.add_argument('--output',required=True); f.add_argument('--interactive',action='store_true'); args=p.parse_args()
    if args.cmd=='factory': print(run_factory(args.brief,args.docs,args.output,args.interactive))
if __name__=='__main__': main()
