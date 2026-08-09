<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use App\Models\Feedback;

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


    public function feedbacks(){
        return $this->hasOne(Feedback::class);
    }

    public function users(){
        return $this->belongsTo(User::class);
    }
}
