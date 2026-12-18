from __future__ import annotations
import ast, csv, datetime, json, math, operator, urllib.request
from pathlib import Path
from forgeai.schemas import ToolDefinition
REGISTRY={
"calculator":ToolDefinition(name="calculator",description="Safely evaluates basic arithmetic.",use_cases=["calculate","cost","total","sum","estimate"],input_schema={"expression":"string"},output_schema={"result":"number"}),
"csv_lookup":ToolDefinition(name="csv_lookup",description="Searches rows in supplied CSV files.",use_cases=["part","catalog","sku","supplier","lookup","inventory"],input_schema={"query":"string","csv_path":"string"},output_schema={"rows":"array"}),
"current_date":ToolDefinition(name="current_date",description="Returns today's ISO date.",use_cases=["today","current date","deadline","date"],input_schema={},output_schema={"date":"string"}),
"weather":ToolDefinition(name="weather",description="Gets current weather from Open-Meteo.",use_cases=["weather","temperature","forecast"],input_schema={"latitude":"number","longitude":"number"},output_schema={"weather":"object"})}
MAX_CSV_BYTES = 5 * 1024 * 1024
def select_tools(requirements)->tuple[list[str],list[dict[str,str]]]:
    corpus=" ".join([requirements.objective]+requirements.expected_capabilities+requirements.scope+requirements.tool_requirements).lower(); chosen=[]; log=[]
    for name,tool in REGISTRY.items():
        match=next((word for word in tool.use_cases if word in corpus),None)
        log.append({"tool":name,"decision":"selected" if match else "rejected","reason":f"Brief indicates '{match}'." if match else "No stated capability requires it."})
        if match: chosen.append(name)
    return chosen,log
def run_tool(name:str, **kwargs):
    if name=="current_date": return {"date":datetime.date.today().isoformat()}
    if name=="calculator":
        expression=kwargs.get("expression", "")
        if not isinstance(expression, str) or len(expression) > 200:
            raise ValueError("Expression must be a string of 200 characters or fewer")
        node=ast.parse(expression,mode="eval")
        def ev(n):
            if isinstance(n,ast.Constant) and type(n.value) in {int,float} and math.isfinite(n.value): return n.value
            if isinstance(n,ast.UnaryOp) and type(n.op) in {ast.UAdd,ast.USub}:
                return {ast.UAdd:operator.pos,ast.USub:operator.neg}[type(n.op)](ev(n.operand))
            if isinstance(n,ast.BinOp) and type(n.op) in {ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow}:
                left,right=ev(n.left),ev(n.right)
                if isinstance(n.op,ast.Pow) and (abs(right)>10 or abs(left)>1_000_000): raise ValueError("Exponent exceeds safety limit")
                result={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.Pow:operator.pow}[type(n.op)](left,right)
                if not math.isfinite(result) or abs(result)>1e100: raise ValueError("Result exceeds safety limit")
                return result
            raise ValueError("Only numeric arithmetic is allowed")
        return {"result":ev(node.body)}
    if name=="csv_lookup":
        q=kwargs["query"].lower(); path=Path(kwargs["csv_path"]).resolve(strict=True)
        allowed_root=kwargs.get("allowed_root")
        if not allowed_root:
            raise ValueError("csv_lookup requires an allowed_root")
        root=Path(allowed_root).resolve(strict=True)
        try: path.relative_to(root)
        except ValueError: raise ValueError("CSV path must be inside allowed_root")
        if path.suffix.lower()!=".csv" or not path.is_file() or path.stat().st_size>MAX_CSV_BYTES:
            raise ValueError("CSV file is invalid or exceeds safety limit")
        with path.open(encoding="utf-8",newline="") as f: return {"rows":[r for r in csv.DictReader(f) if q in json.dumps(r).lower()][:10]}
    if name=="weather":
        latitude=float(kwargs["latitude"]); longitude=float(kwargs["longitude"])
        if not -90<=latitude<=90 or not -180<=longitude<=180: raise ValueError("Coordinates are out of range")
        url=f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m"
        with urllib.request.urlopen(url,timeout=8) as r: return {"weather":json.load(r).get("current",{})}
    raise ValueError(f"Unknown tool {name}")
