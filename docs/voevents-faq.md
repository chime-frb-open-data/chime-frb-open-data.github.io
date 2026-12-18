---
title: VOEvent FAQ
description: "Answers about the CHIME/FRB VOEvent Service: how to subscribe, troubleshooting connections, retractions, localization accuracy and crediting alerts."
---

# Frequently Asked Questions

## Common Questions
???+ help "How do I subscribe to the CHIME/FRB VOEvent Service?"
    Subscriptions are free and, for now, set up by hand. Email the details below to [chimefrb@gmail.com](mailto:chimefrb@gmail.com), or open an issue in the [CHIME/FRB community repository](https://github.com/chime-frb-open-data/community/issues), and we will add you to the service.

    - **Full name**
    - **Affiliation**: your institution, or independent researcher
    - **Location**: city and country
    - **Contact email**
    - **Public IP address** of the machine running your VOEvent broker, for the Comet XML stream. It must be reachable from outside any local router or firewall.
    - **Delivery preference**: how you want to receive alerts, such as the Comet XML stream

    GitHub issues are public. If you prefer not to post your email and IP address there, send them by email instead.

    Allow at least three working days for activation. A web form for subscriptions is on the way and will replace this process.

??? help "We just received a VOEvent, is it a FRB?"
    Alerts are published in real time and are verified by a human after they are sent. Some alerts may later be classified as false positives. Check the status of a specific alert in the [community discussions](https://github.com/chime-frb-open-data/community/discussions).

??? help "We used the service for follow-up observations, what should we do next?"
    We ask that you cite any CHIME/FRB VOEvents that were used to trigger your follow-up observations by their VOEvent IVORN and in addition cite the usage of the Service with the following statement: 
    
    **This research has made use of the CHIME/FRB VOEvent Service.**

??? help "How do we get help regarding issues about the service"
    Search the [community discussions](https://github.com/chime-frb-open-data/community/discussions) for existing answers, or start a new discussion if your question is unresolved.

??? help "How can I contact the CHIME/FRB team for quick questions?"
    Check the [community discussions](https://github.com/chime-frb-open-data/community/discussions). You can start a new discussion for unanswered questions and receive help from a member of the CHIME/FRB team.


## VOEvent Service Questions
??? help "Connection Issues"
    If you have trouble connecting to the service, check each of the following in order.

    ???+ note "Request Subscription"
        Confirm that we have set up your subscription. If you have not heard back, email [chimefrb@gmail.com](mailto:chimefrb@gmail.com).

    ???+ note "Activation Time"
        Allow at least three working days after sending your request for CHIME/FRB to activate the subscription.

    ???+ note "Valid IP Address"
        Verify that the VOEvent broker uses the same IP address you gave in your subscription request. The address must be publicly reachable, with the broker accessible outside any local router or firewall.

??? help "Further Problems"
    Open an issue in the [CHIME/FRB community repository](https://github.com/chime-frb-open-data/community/issues) describing the problem. Include the following diagnostic information.
    
    - Subscriber details: the name, contact email and affiliation in your subscription request
    - Operating System (e.g. Linux)
    - VOEvent broker software and version (e.g. Comet v 3.1.0)
    - Screenshots or code captures of any messages that your broker reports while trying to subscribe. To obtain detailed diagnostic information, run your VOEvent broker in non-demonized mode and high verbosity - for example, see Comet documentation [here](https://comet.transientskp.org/en/stable/usage/broker.html#invoking-comet).

## Technical Questions

??? help "The `known_source_name` Parameter"

    You may see an integer reported as the name of the source in a _subsequent_ VOEvent, rather than a **TNS** name. This number is an internal event registration number for CHIME/FRB, indicating that the source is not yet public.

??? help "Proper credit for CHIME/FRB VOEvent Service"
    When referencing individual FRB alerts in a publication or Astronomer's Telegram (ATel), cite them using their VOEvent IVORNs and include the following statement.
    
    **This research has made use of the CHIME/FRB VOEvent Service.**

??? help "Known telescopes/instruments using CHIME/FRB VOEvents"

    The following is a recent list of all observatories, telescopes, and instruments currently using CHIME/FRB VOEvents.
    
    * _Swift_-GUANO
    * Hat Creek Radio Observatory
    * VERITAS


??? help "Does CHIME/FRB issue retractions for spurious events?"
    Human verification follows publication of real-time VOEvents. An event may subsequently be identified as a false positive, for example due to radio frequency interference (RFI). The detection pipeline applies several stages of RFI filtering, and some false positives still pass through.

    Retraction VOEvents are published in a daily batch around 22:00 Pacific Standard Time for false positives classified in the previous 24 hours.

??? tip "How precise and accurate is the localization region in the VOEvent?"
    The real-time localization is reported as an on-sky circle in celestial coordinates. The precision and accuracy of this circular region is sensitive to whether the FRB was detected in one beam or multiple beams.

    ???+ info "Precision"
        Multi-beam FRB detections typically come with the least precise real-time localization. The error radius can be as large as 1 to 2 degrees, and larger in rare instances. Typically the worst localizations are for events that later turn out to be RFI that was detected in many beams.

        Single-beam FRB detections are typically circular regions with a radius equal to half the detection beam width at 600 MHz, which is about 0.5 degrees. However, it can be much better in some instances, as low as 10 arcminutes. 

    ???+ info "Accuracy"
        The accuracy of real-time localizations has been evaluated and described in [CHIME/FRB Collaboration et al., 2019](https://arxiv.org/abs/1908.03507), using the method of pulsar analogues. 

??? tip "Which FRB parameters are most important?"
    Choose parameters that match your follow-up campaign. For example, one campaign may select bursts with low dispersion measure (DM), while another may target specific repeating sources. The `dm` and `snr` parameters in every VOEvent can be used with thresholds to trigger on CHIME-detected FRBs that have low DM and high-SNR, to study FRBs that are _potentially_ in the local Universe. In a different scenario, a threshold on `timestamp_utc` is important for campaigns looking to achieve very low latency follow-up.
