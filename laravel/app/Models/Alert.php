<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Alert extends Model
{
    //

    protected $fillable = [
        'transaction_id',
        'level',
        'score',
        'explanation',
        'reviewed',
        'reviewed_by',
    ];


    public function transaction(){
        return $this->belongsto(Transaction::class);
    }

    public function reviewer(){
        return $this->belongsto(User::class, 'reviewed_by');
    }
    
    public function users(){
        return $this->belongsTo(User::class);
    }
}
