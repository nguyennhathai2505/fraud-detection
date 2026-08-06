<?php

use App\Http\Controllers\DashboardController;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\UploadController;
use App\Http\Controllers\TransactionController;

Route::get('/', function () {
    return view('welcome');
});


Route::get('/upload', [UploadController::class, 'showForm'])->name('upload.form');
Route::post('/upload', [UploadController::class, 'upload'])->name('upload.submit');

Route::get('/dashboard', [DashboardController::class, 'index'])->name('dashboard');
Route::get('/transaction/{id}', [DashboardController::class, 'show'])->name('transaction.show');