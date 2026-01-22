def get_2fa_code(secret_key):
    """
    Generate a TOTP code for two-factor authentication
    
    Args:
        secret_key (str): The secret key provided during 2FA setup
        
    Returns:
        str: Current 2FA code
    """
    totp = pyotp.TOTP(secret_key)
    return totp.now()

def instagram_login(username, password, secret_key_2fa=None):
    """
    Attempts to login to Instagram using either the provided session information
    or the provided username and password.
    """
    login_via_session = False
    login_via_pw = False
    code_2fa = None
    session_file = "sessions/" + username + "_user_session.json"
    session = None

    # load session
    cl = Client()

    # Check file exists
    if os.path.exists(session_file):
        session = cl.load_settings(session_file)

    if secret_key_2fa:
        code_2fa = get_2fa_code(secret_key_2fa)

    if session:
        try:
            print("Use session to login to username %s, session file: %s" % (username, session_file))
            cl.set_settings(session)
            if code_2fa:
                cl.login(username, password, verification_code=code_2fa)
            else:
                cl.login(username, password)

            # check if session is valid
            try:
                cl.get_timeline_feed()

                return cl
            except LoginRequired:
                logger.info("Session is invalid, need to login via username and password")

                old_session = cl.get_settings()

                # use the same device uuids across logins
                cl.set_settings({})
                cl.set_uuids(old_session["uuids"])

                if code_2fa:
                    cl.login(username, password, verification_code=code_2fa)
                else:
                    cl.login(username, password)
                
                # Remove the session file if it exists
                if os.path.exists(session_file):
                    os.remove(session_file)

                # Save the session file
                cl.dump_settings(session_file)
                login_via_session = True

                return cl
        except Exception as e:
            logger.info("Couldn't login user using session information: %s" % e)

    if not login_via_session:
        try:
            logger.info("Attempting to login via username and password. username: %s" % username)
            print("Attempting to login via username and password. username: %s and code_2fa: %s" % (username, code_2fa) )
            if code_2fa:
                if cl.login(username, password, verification_code=code_2fa):
                    # Save the session file
                    cl.dump_settings(session_file)
                    login_via_pw = True

                    return cl
            else:
                if cl.login(username, password):
                    # Save the session file
                    cl.dump_settings(session_file)
                    login_via_pw = True

                    return cl
        except Exception as e:
            logger.info("Couldn't login user using username and password: %s" % e)

    if not login_via_pw and not login_via_session:
        raise Exception("Couldn't login user with either password or session")

    return cl
