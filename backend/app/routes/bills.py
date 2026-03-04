from flask import Blueprint, jsonify, request
from app.models import Bill

bp = Blueprint('bills', __name__, url_prefix='/bills')

@bp.route('/list', methods=['GET'])
def list_bills():
    bill_type = request.args.get('bill_type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    query = Bill.query

    if bill_type in ['in', 'out']:
        query = query.filter_by(bill_type=bill_type)

    if start_date:
        query = query.filter(Bill.created_at >= start_date)
    if end_date:
        query = query.filter(Bill.created_at <= end_date)

    bills = query.order_by(Bill.created_at.desc()).all()
    return jsonify([b.to_dict() for b in bills])
