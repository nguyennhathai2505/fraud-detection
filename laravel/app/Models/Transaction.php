<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

use Illuminate\Database\Eloquent\Factories\HasFactory;

class Transaction extends Model
{
    //

    use HasFactory;

    protected $fillable = [
        'features',
        'is_fraud',
        'fraud_probability',
        'status',
        'queue_status',
        'job_id',
        'processed_at',
        'explanation'
    ];


    public function feedback(){
        return $this->hasone(Feedback::class);
    }
}
