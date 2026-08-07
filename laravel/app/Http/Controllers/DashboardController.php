<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Transaction;
use App\Models\Alert;

class DashboardController extends Controller
{
    //


    public function index(Request $request){
        $query = Transaction::with('feedbacks');

        if($request->filled('risk')){
            $level = $request->risk;
            if($level ==='high'){
                $query->where('fraud_probability', '>=', 0.7);
            } elseif($level ==='medium'){
                $query->whereBetween('fraud_probability', [0.4, 0.7]);
            } elseif($level === 'low'){
                $query->where('fraud_probability', '<', 0.4);
            }
            
        }

        $sortBy =  $request->input('sort_by', 'created_at');
        $sortOrder = $request->input('sort_order', 'desc');
        $query->orderBy($sortBy, $sortOrder);


        $transactions =  $query->paginate(20);

        $stats = [
            'total' =>Transaction::count(),
            'pending'=>Transaction::where('queue_status', 'pending')->count(),
            'fraud'=>Transaction::where('is_fraud', 1)->count(),
            'alerts'=>Alert::where('reviewed', false)->count()
        ];

        return view('dashboard', compact('transactions', 'stats'));
    }

    public function show($id){
        $transaction =  Transaction::with('feedbacks')->findOrFail($id);
        $explanation = json_decode($transaction->explanation, true);

        return view('transaction-detail', compact('transaction', 'explanation'));
    }
}
