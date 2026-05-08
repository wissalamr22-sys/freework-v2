<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Freelancer extends Model
{
    protected $table = 'freelancers';

    protected $fillable = [
        'utilisateur_id',
        'portfolio',
        'note_moyenne',
        'photo_profil',
        'bio',
    ];

    public function utilisateur()
    {
        return $this->belongsTo(Utilisateur::class, 'utilisateur_id');
    }

    public function specialites()
    {
        return $this->belongsToMany(
            Specialite::class,
            'freelancer_specialites',
            'freelancer_id',
            'specialite_id'
        );
    }

    public function propositions()
    {
        return $this->hasMany(Proposition::class, 'freelancer_id');
    }

    public function evaluations()
    {
        return $this->hasMany(Evaluation::class, 'freelancer_id');
    }
}