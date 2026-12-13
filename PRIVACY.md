# Privacy Policy: Stonebridge YouTube Transcripts plugin for Dify

This plugin connects Dify to Stonebridge's YouTube Actors on Apify. It sends requests only to the Apify API (`https://api.apify.com`).

## Data sent

Each tool sends its inputs to the Apify API, and nothing else:

- **YouTube Transcript**: the video, channel or playlist links or IDs, the language, the output format and the per-channel video limit.
- **YouTube Search**: the search query, the result limit, the upload-date filter and whether to include transcripts.
- **YouTube Comments**: the video link or ID, the comment limit, the sort order and whether to include replies.
- **YouTube Video Details**: the video, channel or playlist links or IDs, the per-channel video limit and whether to include transcripts.
- **YouTube Channel**: the channel links or handles, the search query, the channel limit and whether to include the latest videos.

Every request carries the Apify API token from the plugin credentials in the `Authorization: Bearer` header, and a `User-Agent: stonebridge-dify-plugin/<version>` header that names this plugin and holds no personal data. When you save the credentials, the plugin sends the token to Apify's account endpoint (`/v2/users/me`) to check it.

## Data received

The tools return public YouTube data: transcripts, search results, video details, channel details and public comments. Comments and channel details include the public names and handles of the people who posted them, as YouTube shows them.

## Data stored

The plugin itself stores no inputs, results or credentials and keeps no logs. Dify stores the API token in its credential store.

Each tool call starts an Actor run on your own Apify account. Apify keeps the run's input, log and results (dataset) in your account under your Apify data retention settings, where you can view and delete them.

The Actors run with Apify's limited permissions, so they can only write to their own run storage, not read the rest of your Apify account. The Actor code contacts only YouTube; it sends nothing to Stonebridge. Stonebridge, as the Actor developer, does not see your runs' inputs, logs or results unless you choose to share them (Apify's opt-in "Share run data with developers" setting, or a run link in an issue report). Apify gives Stonebridge usage statistics, such as how many runs and billed results its Actors had.

## Third parties

- **Apify** (apify.com) runs the Actors, stores the run data in your account and bills usage. See Apify's privacy policy: <https://apify.com/privacy-policy>.
- **YouTube** receives the requests the Actor makes on Apify to read public video, comment and channel data. It does not receive your Apify token or any data about your Dify users.

## Contact

hello@stonebridgeapi.com
