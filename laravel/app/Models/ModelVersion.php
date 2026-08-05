<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class ModelVersion extends Model
{
    //

    use HasFactory;

    protected $fillable = [
        'name', 'version', 'file_path', 'type', 'accuracy', 'parameters', 'trained_at'
    ];

    protected $casts = [
         'parameters' => 'array',
        'trained_at' => 'datetime',
    ];
}
