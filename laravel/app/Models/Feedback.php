<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Feedback extends Model
{
    //
    use HasFactory;
    protected $table = 'feedbacks';
    protected $fillable = [
        'transaction_id', 'analyst_id', 'is_fraud','note' // analyst_id ==  user_id
    ];


    public function transaction(){
        return $this->belongsTo(Transaction::class);
    }

    public function analyst(){
        return $this->belongsTo(User::class, 'analyst_id');
    }
}
