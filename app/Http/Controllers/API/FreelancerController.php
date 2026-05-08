<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Freelancer;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;

class FreelancerController extends Controller
{
    public function index()
    {
        $freelancers = Freelancer::with(['utilisateur', 'specialites'])
            ->orderBy('note_moyenne', 'desc')
            ->paginate(20);

        return response()->json($freelancers);
    }

    public function show($id)
    {
        $freelancer = Freelancer::with([
            'utilisateur',
            'specialites',
            'evaluations.client.utilisateur',
        ])->findOrFail($id);

        if ($freelancer->photo_profil) {
            $freelancer->photo_url = asset('storage/' . $freelancer->photo_profil);
        }

        return response()->json($freelancer);
    }

    public function uploadPhoto(Request $request)
    {
        $request->validate([
            'photo' => 'required|image|mimes:jpeg,png,jpg|max:2048',
        ]);

        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Profil freelancer introuvable'], 404);
        }

        if ($freelancer->photo_profil) {
            Storage::disk('public')->delete($freelancer->photo_profil);
        }

        $path = $request->file('photo')->store('photos/freelancers', 'public');
        $freelancer->update(['photo_profil' => $path]);

        return response()->json([
            'success'   => true,
            'photo_url' => asset('storage/' . $path),
        ]);
    }

    public function updateProfile(Request $request)
    {
        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Profil freelancer introuvable'], 404);
        }

        $freelancer->update($request->only(['portfolio', 'bio']));

        $request->user()->update($request->only(['nom', 'prenom', 'num_tel', 'adresse']));

        return response()->json([
            'success'    => true,
            'freelancer' => $freelancer->load('utilisateur', 'specialites'),
        ]);
    }

    public function addSpecialites(Request $request)
    {
        $request->validate([
            'specialite_ids'   => 'required|array',
            'specialite_ids.*' => 'exists:specialites,id',
        ]);

        $freelancer = $request->user()->freelancer;
        $freelancer->specialites()->sync($request->specialite_ids);

        return response()->json([
            'success'     => true,
            'specialites' => $freelancer->specialites,
        ]);
    }
}