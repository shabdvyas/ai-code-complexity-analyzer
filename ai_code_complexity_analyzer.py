"""AI Code Complexity Analyzer - pure stdlib demo."""
import ast
from dataclasses import dataclass, field

BRANCH_NODES = (ast.If, ast.For, ast.While, ast.And, ast.Or,
                ast.ExceptHandler, ast.IfExp, ast.comprehension)

@dataclass
class FunctionReport:
    name: str
    lines: int
    complexity: int
    max_depth: int
    args: int
    suggestions: list = field(default_factory=list)

def nesting_depth(node, depth=0):
    best = depth
    for child in ast.iter_child_nodes(node):
        extra = 1 if isinstance(child, (ast.If, ast.For, ast.While, ast.Try)) else 0
        best = max(best, nesting_depth(child, depth + extra))
    return best

class ComplexityAnalyzer:
    def analyze(self, source):
        tree = ast.parse(source)
        reports = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                reports.append(self._analyze_function(node))
        total_lines = len([l for l in source.splitlines() if l.strip()])
        return reports, total_lines
    def _analyze_function(self, node):
        complexity = 1 + sum(1 for n in ast.walk(node)
                             if isinstance(n, BRANCH_NODES))
        lines = (node.end_lineno or node.lineno) - node.lineno + 1
        depth = nesting_depth(node)
        args = len(node.args.args)
        sugg = []
        if complexity > 10: sugg.append("Split into smaller functions (complexity > 10)")
        if depth > 3: sugg.append("Reduce nesting with guard clauses / early returns")
        if lines > 40: sugg.append("Function is long - extract helper functions")
        if args > 5: sugg.append("Too many parameters - use a dataclass/config object")
        if not sugg: sugg.append("Looks clean - keep it up")
        return FunctionReport(node.name, lines, complexity, depth, args, sugg)
    def grade(self, reports):
        if not reports: return "N/A"
        avg = sum(r.complexity for r in reports) / len(reports)
        for limit, g in [(3,"A"),(5,"B"),(8,"C"),(12,"D")]:
            if avg <= limit: return g
        return "F"
    def report(self, source):
        reports, total = self.analyze(source)
        lines = ["=== AI Code Complexity Analyzer ===",
                 f"Non-empty lines: {total} | Functions: {len(reports)} | Grade: {self.grade(reports)}"]
        for r in sorted(reports, key=lambda x: -x.complexity):
            risk = "HIGH" if r.complexity > 10 else "MED" if r.complexity > 5 else "LOW"
            lines.append(f"{r.name}(): lines={r.lines} complexity={r.complexity} "
                         f"depth={r.max_depth} args={r.args} risk={risk}")
            lines += [f"   -> {s}" for s in r.suggestions]
        return "\n".join(lines)

SAMPLE = """
def grade_student(marks, attendance, bonus, late, excused, extra):
    total = marks + bonus
    if attendance > 90:
        if marks > 80:
            if late:
                total -= 2
            else:
                total += 5
        elif marks > 50:
            total += 2
    for i in range(3):
        if total > 100 and not excused:
            total = 100
    return total

def area(radius):
    return 3.14159 * radius * radius

def classify(n):
    return "even" if n % 2 == 0 else "odd"
"""

def main():
    print(ComplexityAnalyzer().report(SAMPLE))

if __name__ == "__main__":
    main()
