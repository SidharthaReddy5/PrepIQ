from . import aptitude, assistant, auth, coding, dashboard, interview, jobmatch, main, profile, readiness, resume

BLUEPRINTS = [
    main.bp, auth.bp, dashboard.bp, profile.bp, aptitude.bp, coding.bp,
    resume.bp, jobmatch.bp, interview.bp, readiness.bp, assistant.bp,
]


def register_blueprints(app):
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
