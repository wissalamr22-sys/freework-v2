<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Evaluation;
use App\Models\Freelancer;
use App\Models\Client;
use Illuminate\Http\Request;

class EvaluationController extends Controller
{
    public function store(Request $request)
    {
        $request->validate([
            'note'          => 'required|integer|min:1|max:5',
            'commentaire'   => 'nullable|string',
        ]);

        $user = $request->user();
        
        if ($user->role === 'client') {
            $request->validate([
                'freelancer_id' => 'required|exists:freelancers,id',
            ]);
            
            $evaluation = Evaluation::create([
                'client_id'       => $user->client->id,
                'freelancer_id'   => $request->freelancer_id,
                'evaluateur_type' => 'client',
                'note'            => $request->note,
                'commentaire'     => $request->commentaire,
                'date_evaluation' => now()->toDateString(),
            ]);

            $freelancer   = Freelancer::find($request->freelancer_id);
            $newAverage   = Evaluation::where('freelancer_id', $request->freelancer_id)
                                      ->where('evaluateur_type', 'client')
                                      ->avg('note');
            $freelancer->update(['note_moyenne' => round($newAverage, 2)]);
            
        } elseif ($user->role === 'freelancer') {
            $request->validate([
                'client_id' => 'required|exists:clients,id',
            ]);
            
            $evaluation = Evaluation::create([
                'client_id'       => $request->client_id,
                'freelancer_id'   => $user->freelancer->id,
                'evaluateur_type' => 'freelancer',
                'note'            => $request->note,
                'commentaire'     => $request->commentaire,
                'date_evaluation' => now()->toDateString(),
            ]);

            $client     = Client::find($request->client_id);
            $newAverage = Evaluation::where('client_id', $request->client_id)
                                    ->where('evaluateur_type', 'freelancer')
                                    ->avg('note');
            $client->update(['note_moyenne' => round($newAverage, 2)]);
            
        } else {
            return response()->json(['message' => 'Rôle non autorisé pour évaluer'], 403);
        }

        return response()->json([
            'success'    => true,
            'evaluation' => $evaluation,
        ], 201);
    }

    public function freelancerEvaluations($freelancerId)
    {
        $evaluations = Evaluation::with('client.utilisateur')
            ->where('freelancer_id', $freelancerId)
            ->where('evaluateur_type', 'client')
            ->latest()
            ->get();

        return response()->json($evaluations);
    }

    public function clientEvaluations($clientId)
    {
        $evaluations = Evaluation::with('freelancer.utilisateur')
            ->where('client_id', $clientId)
            ->where('evaluateur_type', 'freelancer')
            ->latest()
            ->get();

        return response()->json($evaluations);
    }
}