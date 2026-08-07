<?php

namespace App\Console\Commands;

use Exception;
use Illuminate\Console\Command;
use Illuminate\Support\Facades\Http;

class TriggerModelTraining extends Command
{
    /**
     * The name and signature of the console command.
     *
     * @var string
     */
    protected $signature = 'model:train';


    /**
     * The console command description.
     *
     * @var string
     */
    protected $description = 'Trigger model retraining via FastAPI';

    /**
     * Execute the console command.
     */
    public function handle()
    {
        //
        try{

        $response = Http::post('http://127.0.0.1:8002/train');
        if($response->successful()){
            $this->info("Training triggered successfully!");
        }else{
            $this->error('Training trigger failed'. $response->body());
        }

        }catch(Exception $e){
            $this->error("Error: ".$e->getMessage());
        }
    }
}
