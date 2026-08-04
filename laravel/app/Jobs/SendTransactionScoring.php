<?php

namespace App\Jobs;

use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Foundation\Queue\Queueable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use App\Models\Transaction;
use PhpAmqpLib\Connection\AMQPStreamConnection;
use PhpAmqpLib\Message\AMQPMessage;

class SendTransactionScoring implements ShouldQueue
{
    use Dispatchable, Queueable, InteractsWithQueue, SerializesModels;

    public $transaction;

    /**
     * Create a new job instance.
     */
    public function __construct(Transaction $transaction)
    {
        //

        $this->transaction  =  $transaction;
    }

    /**
     * Execute the job.
     */
    public function handle(): void
    {
        //

        $this->transaction->queue_status = 'processing';
        $this->transaction->save();

        $connection =  new AMQPStreamConnection(
            env('RABBITMQ_HOST'),
            env('RABBITMQ_PORT'),
            env('RABBITMQ_USER'),
            env('RABBITMQ_PASSWORD')
        );

        $channel = $connection->channel();


        $channel->queue_declare('scoring_queue', false, true, false, false);

        $payload = json_encode([
            'transaction_id'=>$this->transaction->id,
        ]);

        $msg = new AMQPMessage($payload, ['delivery_mode'=>AMQPMessage::DELIVERY_MODE_PERSISTENT]);

        $channel->basic_publish($msg, '', 'scoring_queue');

        $channel->close();
        $connection->close();

        $this->transaction->queue_status = 'queued';
        $this->transaction->save();
    }
}
