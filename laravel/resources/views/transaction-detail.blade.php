<!DOCTYPE html>
<html>
<head>
    <title>Transaction #{{ $transaction->id }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 p-6">
    <div class="max-w-4xl mx-auto bg-white p-6 rounded shadow">
        <h1 class="text-2xl font-bold mb-4">Chi tiết giao dịch #{{ $transaction->id }}</h1>

        <div class="grid grid-cols-2 gap-4 mb-6">
            <div>
                <p><strong>Điểm số:</strong> {{ number_format($transaction->fraud_probability * 100, 2) }}%</p>
                <p><strong>Trạng thái:</strong> {{ $transaction->queue_status }}</p>
                <p><strong>Ngày:</strong> {{ $transaction->created_at }}</p>
            </div>
            <div>
                <p><strong>Feedback:</strong>
                    @if($transaction->feedback)
                        {{ $transaction->feedback->is_fraud ? '⚠️ Gian lận' : '✅ Hợp lệ' }}
                        <br><small class="text-gray-500">{{ $transaction->feedback->note }}</small>
                    @else
                        <span class="text-gray-400">Chưa có</span>
                    @endif
                </p>
            </div>
        </div>

        <!-- SHAP Explanation -->
        @if(isset($explanation) && isset($explanation['shap_values']))
        <div class="mb-6">
            <h2 class="text-xl font-bold mb-2">🧠 Giải thích AI (SHAP)</h2>
            <p><strong>XGBoost prob:</strong> {{ number_format($explanation['prob_xgb'] * 100, 2) }}%</p>
            <p><strong>MSE norm:</strong> {{ number_format($explanation['mse_norm'] * 100, 2) }}%</p>
            <p><strong>Base value:</strong> {{ number_format($explanation['base_value'], 4) }}</p>
            <div class="mt-4">
                <canvas id="shapChart" width="600" height="300"></canvas>
            </div>
        </div>
        @endif

        <!-- Feedback form -->
        <div class="border-t pt-4">
            <h2 class="text-xl font-bold mb-2">✍️ Đánh giá</h2>
            <form action="{{ route('feedback.store', $transaction->id) }}" method="POST">
                @csrf
                <div class="flex gap-4 items-center">
                    <select name="is_fraud" class="border rounded px-3 py-2">
                        <option value="1">⚠️ Gian lận</option>
                        <option value="0">✅ Hợp lệ</option>
                    </select>
                    <input type="text" name="note" placeholder="Ghi chú..." class="border rounded px-3 py-2 flex-1">
                    <button type="submit" class="bg-blue-500 text-white px-4 py-2 rounded">Lưu feedback</button>
                </div>
            </form>
        </div>

        <div class="mt-4">
            <a href="{{ route('dashboard') }}" class="text-blue-500">&larr; Quay lại dashboard</a>
        </div>
    </div>

    @if(isset($explanation) && isset($explanation['shap_values']))
    <script>
        const shapValues = @json($explanation['shap_values']);
        const featureNames = @json(array_keys($explanation['features'] ?? range(1, count($shapValues))));
        const colors = shapValues.map(v => v > 0 ? 'rgba(255,99,132,0.8)' : 'rgba(54,162,235,0.8)');

        new Chart(document.getElementById('shapChart'), {
            type: 'bar',
            data: {
                labels: featureNames.slice(0, 10),
                datasets: [{
                    label: 'SHAP Value',
                    data: shapValues.slice(0, 10),
                    backgroundColor: colors.slice(0, 10),
                    borderColor: colors.map(c => c.replace('0.8', '1')),
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { display: false },
                    title: {
                        display: true,
                        text: 'Ảnh hưởng của các feature (10 feature quan trọng nhất)'
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        title: { display: true, text: 'SHAP Value' }
                    }
                }
            }
        });
    </script>
    @endif
</body>
</html>