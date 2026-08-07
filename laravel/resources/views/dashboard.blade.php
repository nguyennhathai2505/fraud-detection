<!DOCTYPE html>
<html>
<head>
    <title>Fraud Detection Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 p-6">
    <div class="max-w-7xl mx-auto">
        <h1 class="text-3xl font-bold mb-6">🛡️ Fraud Detection Dashboard</h1>

        <!-- Thống kê -->
        <div class="grid grid-cols-4 gap-4 mb-6">
            <div class="bg-white p-4 rounded shadow">
                <p class="text-gray-500">Tổng giao dịch</p>
                <p class="text-2xl font-bold">{{ $stats['total'] }}</p>
            </div>
            <div class="bg-white p-4 rounded shadow">
                <p class="text-gray-500">Đang xử lý</p>
                <p class="text-2xl font-bold text-yellow-500">{{ $stats['pending'] }}</p>
            </div>
            <div class="bg-white p-4 rounded shadow">
                <p class="text-gray-500">Gian lận</p>
                <p class="text-2xl font-bold text-red-500">{{ $stats['fraud'] }}</p>
            </div>
            <div class="bg-white p-4 rounded shadow">
                <p class="text-gray-500">Cảnh báo chưa xem</p>
                <p class="text-2xl font-bold text-orange-500">{{ $stats['alerts'] }}</p>
            </div>
        </div>

        <!-- Bộ lọc -->
        <div class="bg-white p-4 rounded shadow mb-6">
            <form method="GET" class="flex gap-4 items-end">
                <div>
                    <label class="block text-sm font-medium">Mức rủi ro</label>
                    <select name="risk" class="border rounded px-3 py-2">
                        <option value="">Tất cả</option>
                        <option value="high" {{ request('risk') == 'high' ? 'selected' : '' }}>Cao (≥0.7)</option>
                        <option value="medium" {{ request('risk') == 'medium' ? 'selected' : '' }}>Trung bình (0.4-0.7)</option>
                        <option value="low" {{ request('risk') == 'low' ? 'selected' : '' }}>Thấp (<0.4)</option>
                    </select>
                </div>
                <div>
                    <label class="block text-sm font-medium">Sắp xếp</label>
                    <select name="sort_by" class="border rounded px-3 py-2">
                        <option value="created_at" {{ request('sort_by') == 'created_at' ? 'selected' : '' }}>Ngày tạo</option>
                        <option value="fraud_probability" {{ request('sort_by') == 'fraud_probability' ? 'selected' : '' }}>Điểm số</option>
                    </select>
                    <select name="sort_order" class="border rounded px-3 py-2">
                        <option value="desc" {{ request('sort_order') == 'desc' ? 'selected' : '' }}>Giảm dần</option>
                        <option value="asc" {{ request('sort_order') == 'asc' ? 'selected' : '' }}>Tăng dần</option>
                    </select>
                </div>
                <button type="submit" class="bg-blue-500 text-white px-4 py-2 rounded">Lọc</button>
            </form>
        </div>

        <!-- Danh sách giao dịch -->
        <div class="bg-white rounded shadow overflow-hidden">
            <table class="min-w-full divide-y divide-gray-200">
                <thead class="bg-gray-50">
                    <tr>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">ID</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Điểm số</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Trạng thái</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Feedback</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Ngày</th>
                        <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Hành động</th>
                    </tr>
                </thead>
                <tbody class="divide-y divide-gray-200">
                    @foreach ($transactions as $tx)
                    <tr>
                        <td class="px-6 py-4">{{ $tx->id }}</td>
                        <td class="px-6 py-4">
                            <span class="px-2 py-1 rounded text-white text-sm 
                                @if($tx->fraud_probability >= 0.7) bg-red-500
                                @elseif($tx->fraud_probability >= 0.4) bg-yellow-500
                                @else bg-green-500 @endif">
                                {{ number_format($tx->fraud_probability * 100, 2) }}%
                            </span>
                        </td>
                        <td class="px-6 py-4">{{ $tx->queue_status }}</td>
                        <td class="px-6 py-4">
                            @if($tx->feedback)
                                {{ $tx->feedback->is_fraud ? '⚠️ Gian lận' : '✅ Hợp lệ' }}
                            @else
                                <span class="text-gray-400">Chưa có</span>
                            @endif
                        </td>
                        <td class="px-6 py-4">{{ $tx->created_at->format('d/m/Y H:i') }}</td>
                        <td class="px-6 py-4">
                            <a href="{{ route('transaction.show', $tx->id) }}" class="text-blue-500 hover:underline">Xem</a>
                        </td>
                    </tr>
                    @endforeach
                </tbody>
            </table>
            <div class="px-6 py-4">
                {{-- {{ $transactions->links() }} --}}
            </div>
        </div>
    </div>
</body>
</html>