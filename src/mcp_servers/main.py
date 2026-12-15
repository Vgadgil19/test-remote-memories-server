import random
from fastmcp import FastMCP

mcp = FastMCP('demo-server')

@mcp.tool
def roll_dice(n_dice : int)->list[int]:
    """ Roll n_dice  sided dice and return the results"""
    return [random.randint(1,6) for _ in range(n_dice)]

@mcp.tool
def calculator(a: float, b: float, operation: str) -> float:
    """Perform add, subtract, multiply, or divide on a and b."""
    op = operation.lower()
    if op == "add":
        return a + b
    elif op == "subtract":
        return a - b
    elif op == "multiply":
        return a * b
    elif op == "divide":
        if b == 0:
            raise ValueError("Cannot divide by zero.")
        return a / b
    else:
        raise ValueError("Operation must be add, subtract, multiply, or divide.")


if __name__ == '__main__':
    mcp.run()
    
    