<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Transaction;
use Illuminate\Support\Facades\Auth;
use App\Models\Feedback;

class FeedbackController extends Controller
{
    //

    public function store(Request $request, $transactionId){
        $request->validate([
            'is_fraud'=>'required|boolean',
            'note'=>'nullable|string|max:255'
        ]);

        $transaction = Transaction::findOrFail($transactionId);

        $feedback = Feedback::updateOrCreate(
            [
                'transaction_id'=>$transactionId
            ],
            [
                'analyst_id'=>Auth::id(),
                'is_fraud'=>$request->is_fraud,
                'note'=>$request->note
            ]
        );

        return redirect()->route('transaction.show', $transactionId)->with('success', 'Feedback saved');
    }
}
