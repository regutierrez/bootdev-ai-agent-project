from pkg.calculator import Calculator
import sys

if __name__ == "__main__":
    calculator = Calculator()
    expression = sys.argv[1]
    result = calculator.evaluate(expression)
    print(result)
