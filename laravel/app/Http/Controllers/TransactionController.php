<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Transaction;
use Illuminate\Support\Facades\Validator;
use App\Jobs\SendTransactionScoring;

class TransactionController extends Controller
{
    //

    public function store(Request $request){
        $validator = Validator::make($request->all(), [
            'features' => 'required|array|size:29',
        ]);

        if($validator->fails()){
            return response()->json(['error'=>$validator->errors()], 422);

        }

        $transaction = Transaction::create([
            'features'=>json_encode($request->features),
            'queue_status'=>'pending',
            'status'=>'pending'
        ]);

        SendTransactionScoring::dispatchSync($transaction);


        return response()->json([
            'message'=>'Transaction received, processing',
            'transaction_id'=>$transaction->id
        ]);
    }
}
