from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from repository import JSONFormulaRepository
from models.context import SolverContext

bp = Blueprint('formulas', __name__)
repo = JSONFormulaRepository()
solver_context = SolverContext()

@bp.route('/', methods=['GET'])
def index():
    formulas = repo.get_all()
    selected_id = request.args.get('selected_id')
    formula_data = repo.get_by_id(selected_id) if selected_id else None
    return render_template('index.html', formulas=formulas, selected_id=selected_id, formula_data=formula_data)

@bp.route('/update-name', methods=['POST'])
def update_name():
    formula_id = request.form.get('formula_id')
    new_name = request.form.get('new_name')
    if formula_id and new_name:
        repo.update_name(formula_id, new_name)
    return redirect(url_for('formulas.index', selected_id=formula_id))

@bp.route('/solve', methods=['POST'])
def solve():
    formula_id = request.form.get('formula_id')
    formula_data = repo.get_by_id(formula_id)
    
    if not formula_data:
        return jsonify({"success": False, "error": "Fórmula não encontrada."}), 404
        
    # Recolhe dinamicamente os parâmetros enviados via formulário HTML
    params = {p: request.form.get(p, 0.0) for p in formula_data['parametros']}
    
    try:
        # Invoca de forma genérica a estratégia pelo ID correspondente
        result = solver_context.execute(formula_id, params)
        return jsonify({"success": True, "result": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400