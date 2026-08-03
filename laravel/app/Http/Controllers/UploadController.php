<?php

namespace App\Http\Controllers;
use App\Models\Transaction;
use Illuminate\Support\Facades\Http;
use Illuminate\Http\Request;

class UploadController extends Controller
{
    //

    public function showForm(){
        return view('upload');
    }

    public function upload(Request $request){
        
        $request->validate([
            'file'=>'required|file|mimes:csv,txt',
        ]);

        $file = $request->file('file');
        $content = file_get_contents($file->getRealPath());        

        $response = Http::attach(
                         'file', $content, $file->getClientOriginalName()
                )->post('http://127.0.0.1:8001/predict_csv');
        

        if($response->failed()){
            return back()->with('Failed to predict: ' . $response->body());
        }

        $results = $response->json()['results'];

        foreach($results as $row){
           $transaction = new Transaction();
            $transaction->is_fraud = $row['prediction'] == 1;
            $transaction->fraud_probability = $row['fraud_probability'];
            $transaction->status = 'processed';
            $transaction->features = json_encode([]); // tạm thời
            $transaction->save();
            
        }

        return view('result', ['results'=>$results]);

    }
}
