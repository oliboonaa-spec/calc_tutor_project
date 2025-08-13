import os
import re
import matplotlib.pyplot as plt
import numpy as np
from django.conf import settings
from django.shortcuts import render
from sympy import symbols, sympify, diff, integrate, limit, solve, latex, Symbol

def preprocess_expression(expr_str):
    # Add * between numbers and variables or parentheses for correct parsing
    expr_str = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', expr_str)
    expr_str = re.sub(r'(\))(\()', r'\1*\2', expr_str)
    expr_str = re.sub(r'([a-zA-Z])(\()', r'\1*\2', expr_str)
    expr_str = re.sub(r'(\))([a-zA-Z])', r'\1*\2', expr_str)
    return expr_str

def tutor_view(request):
    problem = ''
    action = ''
    response = ''
    plot_url = None  # Will hold the URL to the plot image

    if request.method == 'POST':
        problem = request.POST.get('problem', '').strip()
        action = request.POST.get('action', '').strip()

        try:
            # Preprocess and parse expression
            problem_processed = preprocess_expression(problem)
            expr = sympify(problem_processed)

            # Determine variable(s), default to 'x'
            vars_in_expr = sorted(expr.free_symbols, key=lambda s: s.name)
            if not vars_in_expr:
                default_var = Symbol('x')
            else:
                default_var = vars_in_expr[0]

            if action == 'derivative':
                result = diff(expr, default_var)
                response = f"\\text{{Derivative of }} {latex(expr)} \\text{{ w.r.t. }} {latex(default_var)} = {latex(result)}"

                plot_expr = result

            elif action == 'integral':
                result = integrate(expr, default_var)
                response = f"\\text{{Integral of }} {latex(expr)} \\text{{ w.r.t. }} {latex(default_var)} = {latex(result)} + C"

                plot_expr = result

            elif action == 'limit':
                result = limit(expr, default_var, 0)
                response = f"\\lim_{{{latex(default_var)} \\to 0}} {latex(expr)} = {latex(result)}"

                plot_expr = expr  # plot original expr

            elif action == 'solve':
                solutions = solve(expr, default_var)
                if solutions:
                    sol_latex = ", ".join(latex(sol) for sol in solutions)
                    response = f"\\text{{Solutions to }} {latex(expr)} = 0:\\ {sol_latex}"
                else:
                    response = "\\text{No solutions found.}"

                plot_expr = expr  # plot original expr

            else:
                response = "\\text{Unknown action.}"
                plot_expr = expr

            # Generate plot for plot_expr (function of default_var)
            # Use numpy for plotting; create a lambda function from sympy expression
            import sympy as sp
            f_lambdified = sp.lambdify(default_var, plot_expr, modules=['numpy'])

            # Create x values for plot
            x_vals = np.linspace(-10, 10, 400)
            try:
                y_vals = f_lambdified(x_vals)
            except Exception:
                y_vals = np.full_like(x_vals, np.nan)  # fallback if eval fails

            # Clear any existing plots
            plt.clf()
            plt.figure(figsize=(6, 4))
            plt.plot(x_vals, y_vals, label=str(plot_expr))
            plt.axhline(0, color='black', linewidth=0.5)
            plt.axvline(0, color='black', linewidth=0.5)
            plt.title("Plot of the expression")
            plt.xlabel(str(default_var))
            plt.ylabel("y")
            plt.legend()
            plt.grid(True)

            # Ensure media directory exists
            media_dir = settings.MEDIA_ROOT
            os.makedirs(media_dir, exist_ok=True)

            # Save plot image
            plot_filename = "plot.png"
            plot_path = os.path.join(media_dir, plot_filename)
            plt.savefig(plot_path)
            plt.close()

            # URL for the plot image
            plot_url = settings.MEDIA_URL + plot_filename

        except Exception as e:
            response = f"\\text{{Error: {str(e)}}}"

    return render(request, 'tutor/index.html', {
        'problem': problem,
        'action': action,
        'response': response,
        'plot_url': plot_url,
    })
